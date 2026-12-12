#!/usr/bin/env python3
"""optimd.py - CLI del contrato multiagente de optimd.

Reparto de responsabilidades:
  * El modelo (o el agente invocador) hace el trabajo semántico: reestructurar, redactar,
    decidir qué sobra. Entrega su resultado como draft_content / draft_path.
  * Este script hace lo determinista: extraer, normalizar, validar, comparar con el original,
    escribir sin sobrescribir y responder con un estado interpretable por máquina.

Uso:
  optimd.py run --request solicitud.json [--response respuesta.json]
  optimd.py run --source-path X [--draft-path Y] [--level normalize|optimize|engineer] ...
  optimd.py doctor | template --type TIPO | schema

Códigos de salida: 0 ok/ok_with_warnings · 1 failed · 2 needs_input · 64 uso incorrecto.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract as extract_mod  # noqa: E402
import fidelity  # noqa: E402
import mdcheck  # noqa: E402
from _common import (CONTRACT_VERSION, MAX_BYTES, VERSION, OptimdError, decode_bytes,  # noqa: E402
                     find_tool, optional_module, read_bytes, read_text_utf8, sha256_bytes, sha256_file)

SKILL_ROOT = os.path.dirname(HERE)
SCHEMA_PATH = os.path.join(SKILL_ROOT, "contract.schema.json")
TEXT_EXT = {"md", "markdown", "txt", "text"}

FIX_CODES = {"W_FIDELITY_LOSS", "W_BASELINE_ONLY", "W_DOCTYPE_SECTIONS_MISSING", "W_PLACEHOLDER",
             "W_SECTION_EMPTY", "W_LINK_LOCAL_MISSING", "W_HEADING_DUP", "W_IMG_NOALT",
             "W_LINK_GENERIC", "W_DOCTYPE_UNKNOWN"}


# ---------------------------------------------------------------- esquema

def load_schema():
    return json.loads(read_text_utf8(SCHEMA_PATH))


def _type_ok(value, name):
    return {
        "string": isinstance(value, str),
        "boolean": isinstance(value, bool),
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "null": value is None,
    }[name]


def validate_schema(instance, schema, root, path="$"):
    """Validador mínimo (type, enum, required, properties, additionalProperties, items, minLength, $ref)."""
    if "$ref" in schema:
        node = root
        for part in schema["$ref"].lstrip("#/").split("/"):
            node = node[part]
        return validate_schema(instance, node, root, path)
    errors = []
    t = schema.get("type")
    if t:
        types = [t] if isinstance(t, str) else t
        if not any(_type_ok(instance, x) for x in types):
            return [f"{path}: se esperaba {'/'.join(types)}"]
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: valor no permitido {instance!r}; permitidos: {', '.join(map(str, schema['enum']))}")
    if isinstance(instance, str) and len(instance) < schema.get("minLength", 0):
        errors.append(f"{path}: no puede estar vacío")
    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: falta el campo obligatorio {key}")
        props = schema.get("properties", {})
        for key, val in instance.items():
            if key in props:
                errors += validate_schema(val, props[key], root, f"{path}.{key}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: campo desconocido {key}")
    if isinstance(instance, list) and "items" in schema:
        for i, item in enumerate(instance):
            errors += validate_schema(item, schema["items"], root, f"{path}[{i}]")
    return errors


# ---------------------------------------------------------------- utilidades

def looks_like_markdown(text):
    return bool(re.search(r"^(#{1,6} |\s*[-*+] |\s*\d+\. |```|~~~|> |\|.+\|)", text, re.M))


def unique_sibling(path):
    base, ext = os.path.splitext(path)
    if base.endswith(".optimd"):
        stem = base
        n = 2
        while True:
            cand = f"{stem}-{n}{ext}"
            if not os.path.exists(cand):
                return cand
            n += 1
    cand = f"{base}.optimd{ext}"
    if not os.path.exists(cand):
        return cand
    n = 2
    while os.path.exists(f"{base}.optimd-{n}{ext}"):
        n += 1
    return f"{base}.optimd-{n}{ext}"


def write_new(path, text, policy, warnings):
    """Escribe sin sobrescribir (O_EXCL). Con overwrite_authorized hace copia de seguridad previa."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    final = path
    if os.path.exists(path):
        if policy == "overwrite_authorized":
            backup = path + ".optimd-backup"
            n = 2
            while os.path.exists(backup):
                backup = f"{path}.optimd-backup{n}"
                n += 1
            shutil.copy2(path, backup)
            tmp = path + ".optimd-tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            os.replace(tmp, path)
            warnings.append(_w("W_OVERWRITTEN", f"Se reemplazó {os.path.basename(path)} con autorización; "
                                                f"copia de seguridad en {backup}.", "warning"))
            return path
        final = unique_sibling(path)
        warnings.append(_w("W_OUTPUT_EXISTS_RENAMED",
                           f"{os.path.basename(path)} ya existe y no se sobrescribe; se escribió "
                           f"{os.path.basename(final)}.", "info"))
    while True:
        try:
            fd = os.open(final, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            break
        except FileExistsError:
            final = unique_sibling(final)
        except OSError as exc:
            raise OptimdError("E_IO", f"No se pudo escribir {final}: {exc}") from exc
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return final


def _w(code, message, severity="warning", **extra):
    d = {"code": code, "message": message, "severity": severity}
    d.update({k: v for k, v in extra.items() if v is not None})
    return d


def _code(issue_id):
    return issue_id.replace("-", "_")


def read_text_file(path, label):
    if not os.path.exists(path):
        raise OptimdError("E_SOURCE_NOT_FOUND", f"No existe {label}: {path}")
    if os.path.getsize(path) > MAX_BYTES:
        raise OptimdError("E_TOO_LARGE", f"{label} supera el límite de {MAX_BYTES} bytes.")
    text, _enc, _w_ = decode_bytes(read_bytes(path))
    return text


# ---------------------------------------------------------------- pipeline

def run_request(req):
    state = {"mode": None, "level": None, "doc_type": None, "source_type": None}
    try:
        return _run(req, state)
    except OptimdError as exc:
        return _failure(exc, state), (2 if exc.needs_input else 1)
    except Exception as exc:  # defensivo: el contrato siempre devuelve JSON
        err = OptimdError("E_INTERNAL", f"Error interno: {type(exc).__name__}: {exc}")
        return _failure(err, state), 1


def _failure(exc, state):
    status = "needs_input" if exc.needs_input else "failed"
    return {
        "contract_version": CONTRACT_VERSION,
        "status": status,
        "next_action": exc.next_action,
        "mode": state.get("mode"),
        "improvement_level": state.get("level"),
        "output_path": None,
        "output_filename": None,
        "document_type": state.get("doc_type"),
        "validation_status": "not_run",
        "warnings": [],
        "errors": [exc.as_dict()],
        "questions": [exc.hint] if (exc.needs_input and exc.hint) else [],
        "source_traceability": {"source_type": state.get("source_type"), "optimd_version": VERSION,
                                "generated_at": _now()},
    }


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _run(req, state):
    schema = load_schema()
    if not isinstance(req, dict):
        raise OptimdError("E_INVALID_REQUEST", "La solicitud debe ser un objeto JSON.")
    errs = validate_schema(req, schema["$defs"]["request"], schema)
    if errs:
        raise OptimdError("E_INVALID_REQUEST", "Solicitud inválida: " + "; ".join(errs[:6]),
                          hint="Ver contract.schema.json y references/contract.md.")
    sp, sc = req.get("source_path"), req.get("source_content")
    if sp is None and sc is None:
        raise OptimdError("E_INVALID_REQUEST", "Indica source_path o source_content.")
    if sp is not None and sc is not None:
        raise OptimdError("E_INVALID_REQUEST", "Indica solo uno de source_path y source_content.")
    stype = req.get("source_type") or ("file" if sp is not None else "text")
    if stype == "file" and sp is None:
        raise OptimdError("E_INVALID_REQUEST", "source_type=file requiere source_path.")
    if req.get("draft_path") is not None and req.get("draft_content") is not None:
        raise OptimdError("E_INVALID_REQUEST", "Indica solo uno de draft_path y draft_content.")
    level = req.get("improvement_level", "optimize")
    renderer = req.get("target_renderer", "portable")
    policy = req.get("preservation_policy", "keep_original")
    validate_on = req.get("validation_required", True)
    ocr = req.get("ocr_policy", "auto")
    state.update(level=level, source_type=stype)

    ext = os.path.splitext(sp)[1].lower().lstrip(".") if sp else None
    mode = req.get("mode") or (
        ("enhance" if ext in ("md", "markdown") else "convert") if sp is not None
        else ("agentic" if stype == "agent_output" else ("enhance" if stype == "markdown" else "create")))
    state["mode"] = mode

    warnings = []
    trace = {"source_type": stype, "optimd_version": VERSION}
    extraction = None
    if sp is not None:
        sp = os.path.abspath(sp)
        if not os.path.exists(sp):
            raise OptimdError("E_SOURCE_NOT_FOUND", f"No existe el archivo de origen: {sp}")
        if not os.path.isfile(sp):
            raise OptimdError("E_SOURCE_NOT_FOUND", f"La ruta de origen no es un archivo: {sp}")
        sha_before = sha256_file(sp)
        trace.update(source_path=sp, source_sha256=sha_before, source_bytes=os.path.getsize(sp))
        extracted, extraction = extract_mod.extract_file(sp, ocr)
        if ext in TEXT_EXT:
            raw, _enc, _ew = decode_bytes(read_bytes(sp))
            if not raw.strip():
                raise OptimdError("E_EMPTY_INPUT", f"El archivo no contiene texto: {sp}")
            fidelity_base = raw
        else:
            fidelity_base = extracted
        baseline = extracted
        trace["extractor"] = extraction["extractor"]
        trace["encoding"] = extraction.get("encoding")
        trace["pages"] = extraction.get("pages")
    else:
        if not sc.strip():
            raise OptimdError("E_EMPTY_INPUT", "source_content está vacío.")
        data = sc.encode("utf-8")
        sha_before = sha256_bytes(data)
        trace.update(source_path=None, source_sha256=sha_before, source_bytes=len(data), extractor="inline-text")
        fidelity_base = sc
        baseline = sc if looks_like_markdown(sc) else extract_mod.txt_to_md(sc, None)

    # borrador del agente o línea base mecánica
    draft = None
    if req.get("draft_content") is not None:
        draft = req["draft_content"]
    elif req.get("draft_path") is not None:
        draft = read_text_file(req["draft_path"], "draft_path")
    if draft is not None and not draft.strip():
        raise OptimdError("E_EMPTY_INPUT", "El borrador (draft) está vacío.")
    body_src = draft if draft is not None else baseline
    body, changes = mdcheck.normalize(body_src)
    if draft is None and level != "normalize":
        warnings.append(_w("W_BASELINE_ONLY",
                           f"El nivel {level} requiere edición semántica del modelo. Se entregó solo la línea base "
                           "mecánica (nivel normalize). Reintentar aportando draft_content o draft_path.", "warning"))
    trace["draft_provided"] = draft is not None

    # tipo documental y salida
    out_req = req.get("output_path")
    doc_type = req.get("document_type") or mdcheck.infer_doc_type(out_req or sp or "")
    state["doc_type"] = doc_type
    if out_req:
        out = os.path.abspath(out_req)
    elif sp:
        out = os.path.splitext(sp)[0] + ".optimd.md"
    else:
        out = os.path.join(os.getcwd(), "optimd-output", (doc_type if doc_type != "generic" else "document") + ".md")
    if not out.lower().endswith(".md"):
        raise OptimdError("E_INVALID_REQUEST", "output_path debe terminar en .md.")

    # validación previa a la escritura
    validation_status = "not_run"
    checks = {"normalize_changes": changes}
    fid = None
    res = None
    if validate_on:
        res = mdcheck.check_text(body, renderer, doc_type, os.path.dirname(out), out)
        fid = fidelity.compare(fidelity_base, body, 0.9 if level == "normalize" else 0.0)
        validation_status = res["validation_status"]
        if fid["status"] != "ok":
            validation_status = "passed_with_warnings" if validation_status == "passed" else validation_status
            parts = [f"{k}: {len(v)}" for k, v in fid["missing"].items()]
            if fid["word_retention"] < 0.9 and level == "normalize":
                parts.append(f"retención de vocabulario {fid['word_retention']}")
            warnings.append(_w("W_FIDELITY_LOSS", "El resultado no conserva elementos del original (" +
                               ", ".join(parts) + "). Confirmar que la omisión es intencional.", "warning"))
        checks["mdcheck"] = {"counts": res["counts"], "stats": res["stats"], "dialect": renderer}
        checks["fidelity"] = fid
    else:
        warnings.append(_w("W_VALIDATION_SKIPPED", "validation_required=false: no se ejecutaron controles.", "info"))

    errors = []
    if res:
        for it in res["issues"]:
            code = _code(it["id"])
            if it["severity"] == "error":
                errors.append({"code": "E_" + code[2:], "message": it["message"], "recoverable": True,
                               **({"line": it["line"]} if "line" in it else {})})
            elif it["severity"] == "warning":
                warnings.append(_w(code, it["message"], "warning", line=it.get("line"), count=it.get("count")))
    if extraction:
        for loss in extraction["losses"]:
            detail = loss.get("detail", "")
            page = f" (página {loss['page']})" if "page" in loss else ""
            warnings.append(_w("W_EXTRACTION_LOSS", f"{loss['type']}{page}: {detail}", "warning"))
        for note in extraction["warnings"]:
            warnings.append(_w("W_EXTRACTION_NOTE", note, "info"))
        checks["extraction"] = {"format": extraction["format"], "extractor": extraction["extractor"],
                                "pages": extraction.get("pages"), "ocr": extraction.get("ocr")}
    # sin pérdidas silenciosas: la normalización registra cada cambio
    if changes:
        warnings.append(_w("W_NORMALIZED", f"Se aplicaron {len(changes)} corrección(es) mecánica(s).", "info"))

    final = write_new(out, body, policy, warnings)
    # comprobaciones de entrega (QA-09, QA-10)
    written = read_bytes(final)
    try:
        written.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise OptimdError("E_IO", f"El archivo escrito no es UTF-8 válido: {exc}") from exc
    if not final.lower().endswith(".md") or not written.strip():
        raise OptimdError("E_IO", "El archivo escrito no cumple extensión .md o está vacío.")
    unchanged = True
    if sp is not None:
        sha_after = sha256_file(sp) if os.path.exists(sp) else None
        unchanged = sha_after == sha_before
        trace["source_sha256_after"] = sha_after
        if not unchanged and not (policy == "overwrite_authorized" and final == sp):
            raise OptimdError("E_SOURCE_MODIFIED", "El archivo de origen cambió durante la ejecución.")
    trace.update(original_unchanged=unchanged, output_sha256=sha256_bytes(written), generated_at=_now(),
                 extraction_losses=(extraction or {}).get("losses", []))
    checks["delivery"] = {"exists": True, "extension_md": True, "utf8": True, "bytes": len(written)}

    # estado y acción siguiente
    codes = {w["code"] for w in warnings if w["severity"] == "warning"}
    if errors:
        status, action = "failed", "fix"
    elif not codes:
        status, action = "ok", "accept"
    else:
        status = "ok_with_warnings"
        if any(c.startswith("W_SECRET") for c in codes):
            action = "escalate"
        elif codes & FIX_CODES:
            action = "fix"
        else:
            action = "accept"
    if errors:
        validation_status = "failed"
    resp = {
        "contract_version": CONTRACT_VERSION,
        "status": status,
        "next_action": action,
        "mode": mode,
        "improvement_level": level,
        "output_path": final,
        "output_filename": os.path.basename(final),
        "document_type": doc_type,
        "validation_status": validation_status,
        "warnings": warnings,
        "errors": errors,
        "questions": [],
        "source_traceability": trace,
        "checks": checks,
    }
    bad = validate_schema(resp, schema["$defs"]["response"], schema)
    if bad:  # un fallo aquí es un defecto de optimd, no del usuario
        raise OptimdError("E_INTERNAL", "La respuesta no cumple el esquema: " + "; ".join(bad[:4]))
    return resp, (1 if status == "failed" else 0)


# ---------------------------------------------------------------- subcomandos

def _office_fmt_status(tools):
    ok = [f for f in ("odt", "rtf") if extract_mod.pandoc_reads(f)]
    if len(ok) == 2:
        return "disponible (pandoc)"
    if tools["soffice"]:
        via = "pandoc: " + ", ".join(ok) + "; " if ok else ""
        return f"disponible ({via}resto vía LibreOffice)"
    if ok:
        return "parcial: pandoc solo lee " + ", ".join(ok) + " (falta LibreOffice para el resto)"
    return "falta pandoc con lectores odt/rtf o LibreOffice"


def doctor():
    mods = {m: optional_module(m) is not None for m in ("pdfplumber", "pypdf", "docx")}
    tools = {t: find_tool(t) is not None for t in ("pandoc", "tesseract", "pdftoppm", "soffice")}
    pdf = "pdfplumber" if mods["pdfplumber"] else ("pypdf" if mods["pypdf"] else None)
    formats = {
        "md/markdown/txt/html/csv/json/xml/docx": "disponible (biblioteca estándar)",
        "pdf": f"disponible ({pdf})" if pdf else "falta pdfplumber o pypdf",
        "pdf_escaneado_ocr": "disponible" if tools["tesseract"] and tools["pdftoppm"] else "falta tesseract y/o pdftoppm",
        "odt/rtf": _office_fmt_status(tools),
        "doc": "disponible (LibreOffice)" if tools["soffice"] else "falta LibreOffice",
    }
    return {"optimd_version": VERSION, "python": sys.version.split()[0], "modules": mods, "tools": tools,
            "formats": formats,
            "note": "«disponible» indica que la dependencia existe; el soporte real lo demuestra la suite de pruebas."}


def build_request_from_args(a):
    req = {}
    for flag, key in (("source_path", "source_path"), ("draft_path", "draft_path"), ("level", "improvement_level"),
                      ("document_type", "document_type"), ("renderer", "target_renderer"), ("out", "output_path"),
                      ("policy", "preservation_policy"), ("mode", "mode"), ("ocr", "ocr_policy"),
                      ("source_type", "source_type")):
        v = getattr(a, flag, None)
        if v is not None:
            req[key] = v
    if a.no_validation:
        req["validation_required"] = False
    return req


def main(argv=None):
    ap = argparse.ArgumentParser(prog="optimd.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="ejecuta una solicitud del contrato")
    r.add_argument("--request", help="JSON de solicitud ('-' para stdin)")
    r.add_argument("--response", help="archivo donde guardar la respuesta JSON (no se sobrescribe)")
    r.add_argument("--source-path")
    r.add_argument("--source-type", choices=["file", "text", "markdown", "agent_output"])
    r.add_argument("--draft-path")
    r.add_argument("--level", choices=["normalize", "optimize", "engineer"])
    r.add_argument("--document-type")
    r.add_argument("--renderer", choices=["portable", "commonmark", "gfm"])
    r.add_argument("--out")
    r.add_argument("--policy", choices=["keep_original", "overwrite_authorized"])
    r.add_argument("--mode", choices=["enhance", "create", "convert", "agentic"])
    r.add_argument("--ocr", choices=["auto", "off"])
    r.add_argument("--no-validation", action="store_true")
    sub.add_parser("doctor", help="informa de dependencias y formatos disponibles")
    t = sub.add_parser("template", help="imprime una plantilla")
    t.add_argument("--type", required=True)
    sub.add_parser("schema", help="imprime la ruta del esquema del contrato")
    args = ap.parse_args(argv)

    if args.cmd == "doctor":
        print(json.dumps(doctor(), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "schema":
        print(SCHEMA_PATH)
        return 0
    if args.cmd == "template":
        path = os.path.join(SKILL_ROOT, "templates", f"{args.type}.template.md")
        if not os.path.isfile(path):
            avail = sorted(f.split(".")[0] for f in os.listdir(os.path.join(SKILL_ROOT, "templates")))
            print(json.dumps({"error": f"No hay plantilla para {args.type}", "disponibles": avail}, ensure_ascii=False))
            return 1
        sys.stdout.write(read_text_utf8(path))
        return 0

    try:
        if args.request:
            raw = sys.stdin.read() if args.request == "-" else read_text_utf8(args.request)
            req = json.loads(raw)
        else:
            req = build_request_from_args(args)
    except (OSError, ValueError) as exc:
        resp = _failure(OptimdError("E_INVALID_REQUEST", f"No se pudo leer la solicitud: {exc}"), {})
        print(json.dumps(resp, ensure_ascii=False, indent=2))
        return 1
    resp, code = run_request(req)
    text = json.dumps(resp, ensure_ascii=False, indent=2)
    if args.response:
        try:
            fd = os.open(args.response, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text + "\n")
        except OSError as exc:
            sys.stderr.write(f"No se pudo guardar la respuesta: {exc}\n")
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
