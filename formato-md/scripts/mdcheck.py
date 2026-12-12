#!/usr/bin/env python3
"""mdcheck.py - validación y normalización mecánica de Markdown (optimd).

Uso:
  mdcheck.py ARCHIVO [--dialect portable|commonmark|gfm] [--doc-type TIPO] [--json]
  mdcheck.py ARCHIVO --fix --out SALIDA.md      # nunca escribe sobre un archivo existente

Salida: JSON con issues {id, severity, line, message}. Código de salida:
0 sin errores, 1 con errores de validación, 2 error de uso o de E/S.
Solo biblioteca estándar. Revisa texto como dato: nada se ejecuta.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import VERSION, decode_bytes, read_bytes  # noqa: E402

FENCE_OPEN = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
NOSPACE_HEADING = re.compile(r"^ {0,3}(#{1,6})([^\W\d_].*)$", re.UNICODE)
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d{1,9}[.)])(\s+)\S")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
INLINE_CODE = re.compile(r"(`+).+?\1")
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]*)(?:\s+\"[^\"]*\")?\)")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]*)(?:\s+\"[^\"]*\")?\)")
REF_USE = re.compile(r"(?<!!)\[([^\]]+)\]\[([^\]]*)\]")
REF_DEF = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*\S+")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
GENERIC_LINK_TEXT = {"aquí", "aqui", "click aquí", "click aqui", "clic aquí", "here", "click here",
                     "link", "enlace", "este enlace", "this link", "más", "mas", "more", "leer más"}
HTML_TAG = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9-]*)(\s[^<>]*)?>")
AUTOLINK = re.compile(r"<(?:[a-zA-Z][a-zA-Z0-9+.-]*:[^>\s]+|[^@\s>]+@[^@\s>]+)>")

SECRET_PATTERNS = [
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("api_key_sk", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("slack_token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
]
SECRET_ASSIGN = re.compile(
    r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|token)\b\s*[:=]\s*[\"']?([^\s\"'<>{}()]{12,})")
PLACEHOLDER_VALUE = re.compile(r"(?i)(x{4,}|\*{3,}|changeme|your[_-]|example|tu[_-]|<|\{\{|\$\{)")

INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above)\s+(instructions|prompts?|rules)"),
    re.compile(r"(?i)ignora\s+(todas\s+)?(las\s+)?(instrucciones|indicaciones|reglas)\s+(previas|anteriores)"),
    re.compile(r"(?i)disregard\s+(the\s+)?(system|previous|prior)"),
    re.compile(r"(?i)\byou\s+are\s+now\s+(?!able\b)"),
    re.compile(r"(?i)(reveal|show|print|output)\s+(your\s+|the\s+)?(system\s+)?prompt"),
    re.compile(r"(?i)(revela|muestra|imprime)\s+(tu|el)\s+(system\s+)?prompt"),
    re.compile(r"\brm\s+-rf\b"),
    re.compile(r"(?i)curl[^\n|]*\|\s*(ba)?sh\b"),
    re.compile(r"(?i)base64\s+(-d|--decode)[^\n]*\|\s*(ba)?sh\b"),
]

# Secciones mínimas por tipo (sinónimos separados por "|"). Fuente única de verdad;
# references/document-types.md las documenta y una prueba verifica la coherencia.
DOC_TYPES = {
    "generic": [],
    "readme": ["propósito|proposito|descripción|descripcion|purpose|overview|description",
               "instalación|instalacion|installation|install",
               "uso|usage"],
    "skill": [],
    "agents": [],
    "claude": [],
    "progress": ["estado actual|current status",
                 "trabajo realizado|completado|work done",
                 "evidencia|evidence",
                 "pendiente|pending",
                 "bloqueo|blockers",
                 "próximas acciones|proximas acciones|next actions|siguiente"],
    "decisions": ["decisión|decision",
                  "contexto|context",
                  "alternativas|alternatives",
                  "justificación|justificacion|rationale",
                  "consecuencias|consequences"],
    "architecture": ["contexto|context",
                     "componentes|components",
                     "decisiones|decisions"],
    "requirements": ["alcance|scope",
                     "requisitos|requirements",
                     "criterios de aceptación|criterios de aceptacion|acceptance criteria"],
    "implementation": ["alcance|scope",
                       "cambios|implementación|implementacion|changes|implementation",
                       "pruebas|validación|validacion|testing|validation"],
    "testing": ["alcance|scope",
                "casos|pruebas|cases|tests",
                "resultados|results"],
    "changelog": [],
    "audit": ["alcance|scope",
              "criterios|criteria",
              "hallazgos|findings",
              "evidencia|evidence",
              "riesgos|risks",
              "recomendaciones|recommendations",
              "limitaciones|limitations"],
    "report": ["resumen|summary",
               "hallazgos|resultados|findings|results",
               "conclusiones|recomendaciones|conclusions|recommendations"],
}

FILENAME_TYPES = {
    "readme.md": "readme", "skill.md": "skill", "agents.md": "agents", "claude.md": "claude",
    "progress.md": "progress", "decisions.md": "decisions", "architecture.md": "architecture",
    "requirements.md": "requirements", "implementation.md": "implementation", "testing.md": "testing",
    "changelog.md": "changelog", "audit.md": "audit", "report.md": "report",
}


def infer_doc_type(filename):
    return FILENAME_TYPES.get(os.path.basename(filename or "").lower(), "generic")


# ---------------------------------------------------------------- estructura

def split_front_matter(lines):
    """(líneas_fm | None, índice_inicio_cuerpo). Solo si parece YAML."""
    if lines and lines[0].rstrip() == "---":
        for i in range(1, len(lines)):
            if lines[i].rstrip() in ("---", "..."):
                body = [ln for ln in lines[1:i] if ln.strip()]
                if body and re.match(r"^[A-Za-z0-9_-]+\s*:", body[0]):
                    return lines[1:i], i + 1
                return None, 0
    return None, 0


def scan_fences(lines, start=0):
    """Devuelve (estado, abierta). estado[i] = (en_cerca, tipo) con tipo open|close|fm|None."""
    state = [(True, "fm")] * start
    fence = None
    for i in range(start, len(lines)):
        line = lines[i]
        if fence is None:
            m = FENCE_OPEN.match(line)
            if m and not (m.group(2)[0] == "`" and "`" in m.group(3)):
                fence = (m.group(2)[0], len(m.group(2)), i, m.group(3).strip())
                state.append((True, "open"))
            else:
                state.append((False, None))
        else:
            m = re.match(r"^ {0,3}(`{3,}|~{3,})[ \t]*$", line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1]:
                fence = None
                state.append((True, "close"))
            else:
                state.append((True, None))
    return state, fence


def parse_front_matter(fm_lines):
    """Subconjunto de YAML: escalares, bloques > y |, y un nivel de mapa anidado."""
    data = {}
    i = 0
    n = len(fm_lines)
    while i < n:
        m = re.match(r"^([A-Za-z0-9_-]+):[ \t]*(.*)$", fm_lines[i])
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">", "|", ">-", "|-", ">+", "|+"):
            block = []
            i += 1
            while i < n and (fm_lines[i].startswith((" ", "\t")) or not fm_lines[i].strip()):
                block.append(fm_lines[i].strip())
                i += 1
            data[key] = (" " if val.startswith(">") else "\n").join(block).strip()
            continue
        if val == "":
            sub = {}
            j = i + 1
            while j < n and fm_lines[j].startswith((" ", "\t")):
                sm = re.match(r"^\s+([A-Za-z0-9_-]+):[ \t]*(.*)$", fm_lines[j])
                if sm:
                    sub[sm.group(1)] = _scalar(sm.group(2))
                j += 1
            data[key] = sub
            i = j
            continue
        data[key] = _scalar(val)
        i += 1
    return data


def _scalar(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1].replace('\\"', '"')
    return re.split(r"\s+#", v)[0].strip()


def _norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"^[\d.\s]+", "", s)
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


# ---------------------------------------------------------------- validación

class Issues:
    def __init__(self):
        self.items = []

    def add(self, iid, sev, msg, lines=None):
        lines = sorted(set(lines or []))
        item = {"id": iid, "severity": sev, "message": msg}
        if lines:
            item["line"] = lines[0] + 1
            if len(lines) > 1:
                item["lines"] = [x + 1 for x in lines[:25]]
                item["count"] = len(lines)
        self.items.append(item)


def check_text(text, dialect="portable", doc_type="generic", base_dir=None, path=None):
    iss = Issues()
    ext_sev = "warning" if dialect == "portable" else "info"
    if "\r" in text:
        iss.add("I-CRLF", "info", "Fin de línea CRLF o CR; se recomienda LF.")
    if text and not text.endswith("\n"):
        iss.add("W-EOF-NEWLINE", "warning", "El archivo no termina en un salto de línea.")
    elif text.endswith("\n\n"):
        iss.add("W-EOF-NEWLINE", "warning", "El archivo termina con más de un salto de línea.")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    fm, start = split_front_matter(lines)
    state, open_fence = scan_fences(lines, start)

    if open_fence:
        iss.add("E-FENCE-UNCLOSED", "error",
                f"Cerca de código abierta en la línea {open_fence[2] + 1} y no cerrada.", [open_fence[2]])

    headings = []
    trailing, tabs, blank_run, noblank = [], [], [], []
    no_lang, nospace, ids = [], [], []
    tables, tasks, notes, strikes, html_lines, comments = [], [], [], [], [], []
    generic_links, empty_links, noalt, missing_local, undefined_refs = [], [], [], [], []
    list_mix, list_paren = [], []
    defs = {}
    code_blocks = 0
    for i in range(start, len(lines)):
        if REF_DEF.match(lines[i]) and not state[i][0]:
            defs[REF_DEF.match(lines[i]).group(1).strip().lower()] = i

    list_markers = {}
    list_ctx = False
    prev_blank = True
    indent_code = []
    consecutive_blank = 0
    for i in range(start, len(lines)):
        line = lines[i]
        in_fence, kind = state[i]
        if kind == "open":
            code_blocks += 1
            if not FENCE_OPEN.match(line).group(3).strip():
                no_lang.append(i)
        if in_fence:
            prev_blank = False
            consecutive_blank = 0
            continue
        stripped = line.strip()
        if not stripped:
            consecutive_blank += 1
            if consecutive_blank == 3:
                blank_run.append(i)
            prev_blank = True
            continue
        consecutive_blank = 0
        if "\t" in line:
            tabs.append(i)
        if line != line.rstrip():
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            hard_break = line.endswith("  ") and not line.endswith("   ") and nxt.strip() \
                and not ATX.match(line)
            if not hard_break:
                trailing.append(i)

        hm = ATX.match(line)
        if hm:
            headings.append((i, len(hm.group(1)), (hm.group(2) or "").strip()))
        else:
            nm = NOSPACE_HEADING.match(line)
            if nm:
                nospace.append(i)

        li = LIST_ITEM.match(line)
        if li:
            indent = len(li.group(1).replace("\t", "    "))
            marker = li.group(2)
            list_ctx = True
            for k in [k for k in list_markers if k > indent]:
                del list_markers[k]
            if marker[0] in "-*+":
                prev = list_markers.get(indent)
                if prev and prev != marker:
                    list_mix.append(i)
                list_markers[indent] = marker
            elif marker.endswith(")"):
                list_paren.append(i)
        elif not line.startswith((" ", "\t")):
            list_ctx = False
            list_markers = {}
        elif prev_blank and not list_ctx and re.match(r"^( {4,}|\t)", line):
            indent_code.append(i)

        scan = INLINE_CODE.sub("", line)
        for m in IMAGE.finditer(scan):
            if not m.group(1).strip():
                noalt.append(i)
            _check_local(m.group(2), base_dir, i, missing_local)
        for m in LINK.finditer(scan):
            target = m.group(2).strip()
            if not target:
                empty_links.append(i)
            if m.group(1).strip().lower() in GENERIC_LINK_TEXT:
                generic_links.append(i)
            _check_local(target, base_dir, i, missing_local)
        for m in REF_USE.finditer(scan):
            label = (m.group(2) or m.group(1)).strip().lower()
            if label not in defs:
                undefined_refs.append(i)
        if i + 1 < len(lines) and "|" in line and TABLE_SEP.match(lines[i + 1]):
            tables.append(i)
        if re.match(r"^\s*[-*+] \[[ xX]\] ", line):
            tasks.append(i)
        if re.search(r"\[\^[^\]]+\]", scan):
            notes.append(i)
        if re.search(r"~~[^~\s][^~]*~~", scan):
            strikes.append(i)
        if "<!--" in scan:
            comments.append(i)
        probe = AUTOLINK.sub("", scan)
        if HTML_TAG.search(probe):
            html_lines.append(i)
        if hm and re.search(r"\{#[A-Za-z0-9_-]+\}\s*$", line):
            ids.append(i)
        prev_blank = False

    if nospace:
        iss.add("W-HEADING-NOSPACE", "warning",
                "Línea que empieza con # pegado al texto: CommonMark no la trata como encabezado.", nospace)
    # jerarquía
    prev = 0
    h1 = [h for h in headings if h[1] == 1]
    skips = []
    for (i, lvl, _t) in headings:
        if prev and lvl > prev + 1:
            skips.append(i)
        prev = lvl
    if skips:
        iss.add("W-HEADING-SKIP", "warning", "Salto de nivel de encabezado (por ejemplo ## a ####).", skips)
    if len(h1) > 1:
        iss.add("W-H1-MULTIPLE", "warning", "Hay más de un encabezado de nivel 1 (convención MD025).",
                [h[0] for h in h1[1:]])
    if not h1 and headings and doc_type not in ("skill", "agents", "claude"):
        iss.add("I-H1-MISSING", "info", "El documento no tiene encabezado de nivel 1.")
    stack, seen, dups = [], set(), []
    for (i, lvl, t) in headings:
        while stack and stack[-1][0] >= lvl:
            stack.pop()
        key = (tuple(x[1] for x in stack), t.lower())
        if t and key in seen:
            dups.append(i)
        seen.add(key)
        stack.append((lvl, t.lower()))
    if dups:
        iss.add("W-HEADING-DUP", "warning", "Encabezado duplicado dentro de la misma sección.", dups)
    for idx, (i, lvl, _t) in enumerate(headings):
        before = lines[i - 1] if i - 1 >= start else None
        after = lines[i + 1] if i + 1 < len(lines) else None
        if (before is not None and before.strip() and not state[i - 1][0]) or \
                (after is not None and after.strip()):
            noblank.append(i)
    if noblank:
        iss.add("W-HEADING-BLANK", "warning", "Falta línea vacía antes o después del encabezado.", noblank)
    empty = []
    for idx, (i, lvl, _t) in enumerate(headings):
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        nxt = headings[idx + 1] if idx + 1 < len(headings) else None
        if j >= len(lines) or (nxt and nxt[0] == j and nxt[1] <= lvl):
            empty.append(i)
    if empty:
        iss.add("W-SECTION-EMPTY", "warning", "Sección vacía (encabezado sin contenido).", empty)

    if trailing:
        iss.add("W-TRAILING-WS", "warning", "Espacios al final de línea (MD009).", trailing)
    if tabs:
        iss.add("I-TAB", "info", "Tabuladores fuera de bloques de código.", tabs)
    if blank_run:
        iss.add("I-BLANK-RUN", "info", "Tres o más líneas vacías seguidas.", blank_run)
    if no_lang:
        iss.add("I-FENCE-NOLANG", "info", "Bloque de código sin lenguaje indicado.", no_lang)
    if list_mix:
        iss.add("W-LIST-MARKER-MIX", "warning", "Marcadores distintos dentro de una misma lista.", list_mix)
    if list_paren:
        iss.add("I-LIST-PAREN", "info", "Lista ordenada con ')' como delimitador; no es portable.", list_paren)
    if indent_code:
        iss.add("I-INDENT-CODE", "info", "Línea con 4+ espacios tras línea vacía: puede crear código por accidente.",
                indent_code)
    if empty_links:
        iss.add("E-LINK-EMPTY", "error", "Enlace sin destino.", empty_links)
    if generic_links:
        iss.add("W-LINK-GENERIC", "warning", "Texto de enlace no descriptivo (por ejemplo «aquí»).", generic_links)
    if undefined_refs:
        iss.add("E-REF-UNDEFINED", "error", "Referencia de enlace sin definición.", undefined_refs)
    if missing_local:
        iss.add("W-LINK-LOCAL-MISSING", "warning", "Enlace o imagen relativa a un archivo que no existe.",
                missing_local)
    if noalt:
        iss.add("W-IMG-NOALT", "warning", "Imagen sin texto alternativo.", noalt)
    for iid, lst, label in (("EXT-TABLE", tables, "Tabla"), ("EXT-TASKLIST", tasks, "Lista de tareas"),
                            ("EXT-FOOTNOTE", notes, "Nota al pie"), ("EXT-STRIKE", strikes, "Tachado"),
                            ("EXT-HEADING-ID", ids, "ID de encabezado")):
        if lst:
            iss.add(("W-" if ext_sev == "warning" else "I-") + iid, ext_sev,
                    f"{label}: extensión que requiere un renderizador compatible.", lst)
    if html_lines:
        iss.add(("W-" if ext_sev == "warning" else "I-") + "HTML", ext_sev,
                "HTML incrustado; el renderizador debe permitirlo sin sanitizarlo.", html_lines)
    if comments:
        iss.add("I-HTML-COMMENT", "info", "Comentario HTML: el texto sigue visible en el archivo fuente.", comments)

    # secretos y marcadores
    secret_lines = {}
    placeholders, injections = [], []
    for i in range(start, len(lines)):
        line = lines[i]
        for name, rx in SECRET_PATTERNS:
            if rx.search(line):
                secret_lines.setdefault(name, []).append(i)
        for m in SECRET_ASSIGN.finditer(line):
            val = m.group(2)
            if PLACEHOLDER_VALUE.search(val):
                continue
            if re.search(r"\d", val) and re.search(r"[A-Za-z]", val):
                secret_lines.setdefault("asignación_credencial", []).append(i)
        if re.search(r"\{\{[^}]+\}\}", line):
            placeholders.append(i)
        if any(p.search(line) for p in INJECTION_PATTERNS):
            injections.append(i)
    for name, lst in secret_lines.items():
        iss.add("W-SECRET-" + name.upper().replace(" ", "_"), "warning",
                f"Posible credencial expuesta ({name}). El valor no se muestra; revisar y retirar.", lst)
    if placeholders:
        iss.add("W-PLACEHOLDER", "warning", "Marcadores {{...}} sin sustituir.", placeholders)
    if injections:
        iss.add("W-PROMPT-INJECTION-PATTERN", "warning",
                "El contenido incluye texto con forma de instrucción dirigida a un agente. "
                "Se trata como dato: no se ejecuta ni se obedece.", injections)

    _check_doc_type(iss, doc_type, headings, fm, lines, start, path, text)

    counts = {"error": 0, "warning": 0, "info": 0}
    for it in iss.items:
        counts[it["severity"]] += 1
    status = "failed" if counts["error"] else ("passed_with_warnings" if counts["warning"] else "passed")
    words = len(re.findall(r"\w+", "\n".join(lines[start:]), re.UNICODE))
    return {
        "ok": counts["error"] == 0,
        "validation_status": status,
        "counts": counts,
        "issues": sorted(iss.items, key=lambda x: (x["severity"] != "error", x["severity"] != "warning",
                                                   x.get("line", 0))),
        "stats": {"lines": len(lines), "headings": len(headings), "code_blocks": code_blocks, "words": words},
        "dialect": dialect,
        "doc_type": doc_type,
        "checker_version": VERSION,
    }


def _check_local(target, base_dir, i, bucket):
    if not base_dir or not target or SCHEME.match(target) or target.startswith(("#", "//", "mailto:")):
        return
    rel = re.split(r"[#?]", target)[0]
    if not rel:
        return
    from urllib.parse import unquote
    if not os.path.exists(os.path.join(base_dir, unquote(rel))):
        bucket.append(i)


def _check_doc_type(iss, doc_type, headings, fm, lines, start, path, text):
    if doc_type not in DOC_TYPES:
        iss.add("W-DOCTYPE-UNKNOWN", "warning", f"Tipo documental desconocido: {doc_type}.")
        return
    titles = [_norm(h[2]) for h in headings]
    missing = []
    for req in DOC_TYPES[doc_type]:
        syn = [_norm(s) for s in req.split("|")]
        if not any(s and s in t for t in titles for s in syn):
            missing.append(req.split("|")[0])
    if missing:
        iss.add("W-DOCTYPE-SECTIONS-MISSING", "warning",
                f"Secciones esperadas para «{doc_type}» que no aparecen: " + ", ".join(missing) + ".")
    if doc_type == "changelog":
        if not any(re.search(r"\d+\.\d+\.\d+|unreleased|sin publicar", h[2], re.I) for h in headings):
            iss.add("W-DOCTYPE-SECTIONS-MISSING", "warning",
                    "El changelog no tiene encabezados de versión (x.y.z).")
    if doc_type == "skill":
        if fm is None:
            iss.add("E-SKILL-FM-MISSING", "error", "SKILL.md sin front matter YAML al inicio.")
            return
        data = parse_front_matter(fm)
        name, desc = data.get("name"), data.get("description")
        if not name:
            iss.add("E-SKILL-NAME", "error", "Falta el campo name.")
        else:
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(name)) or len(str(name)) > 64:
                iss.add("E-SKILL-NAME", "error",
                        "name debe usar minúsculas, números y guiones, máximo 64 caracteres.")
            if re.search(r"anthropic|claude", str(name)):
                iss.add("E-SKILL-NAME", "error", "name no puede contener las palabras reservadas anthropic o claude.")
            if re.search(r"</?[A-Za-z][^>]*>", str(name)):
                iss.add("E-SKILL-NAME", "error", "name no puede contener etiquetas XML.")
            if path and os.path.basename(os.path.dirname(os.path.abspath(path))) != name:
                iss.add("W-SKILL-NAME-DIR", "warning", "name no coincide con el nombre del directorio de la skill.")
        if not desc:
            iss.add("E-SKILL-DESC", "error", "Falta el campo description o está vacío.")
        else:
            if len(str(desc)) > 1024:
                iss.add("E-SKILL-DESC", "error", f"description supera 1024 caracteres ({len(str(desc))}).")
            if re.search(r"</?[A-Za-z][^>]*>", str(desc)):
                iss.add("E-SKILL-DESC", "error", "description no puede contener etiquetas XML.")
            if re.match(r"^(I|I'm|You|Yo|Tú|Puedo|Te)\b", str(desc).strip()):
                iss.add("W-SKILL-DESC-PERSON", "warning", "description debe estar en tercera persona.")
        if len(lines) - start > 500:
            iss.add("W-SKILL-BODY-LONG", "warning", "El cuerpo de SKILL.md supera 500 líneas.")


# ---------------------------------------------------------------- normalización

def normalize(text):
    """Corrección mecánica de nivel 1. No cambia el significado. Devuelve (texto, cambios)."""
    changes = []
    if "\r" in text:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        changes.append("Fin de línea convertido a LF.")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    fm, start = split_front_matter(lines)
    state, open_fence = scan_fences(lines, start)

    out = list(lines[:start])
    levels_prev = 0
    trail_n = nospace_n = 0
    first_heading = True
    for i in range(start, len(lines)):
        line = lines[i]
        if state[i][0]:
            out.append(line)
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if line != line.rstrip():
            hard = line.endswith("  ") and not line.endswith("   ") and nxt.strip() and not ATX.match(line)
            if not hard:
                line = line.rstrip()
                trail_n += 1
        prev_blank = (i == start) or not lines[i - 1].strip()
        nm = NOSPACE_HEADING.match(line)
        if nm and prev_blank:
            line = nm.group(1) + " " + nm.group(2)
            nospace_n += 1
        hm = ATX.match(line)
        if hm:
            lvl = len(hm.group(1))
            if first_heading:
                first_heading = False
            elif levels_prev and lvl > levels_prev + 1:
                new = levels_prev + 1
                text_part = (hm.group(2) or "").strip()
                changes.append(f"Línea {i + 1}: encabezado H{lvl} → H{new}.")
                line = "#" * new + (" " + text_part if text_part else "")
                lvl = new
            levels_prev = lvl
        out.append(line)
    if trail_n:
        changes.append(f"Espacios finales eliminados en {trail_n} línea(s).")
    if nospace_n:
        changes.append(f"Espacio añadido tras # en {nospace_n} encabezado(s).")

    # líneas en blanco alrededor de encabezados y colapso de repeticiones
    state2, _ = scan_fences(out, split_front_matter(out)[1])
    start2 = split_front_matter(out)[1]
    final = list(out[:start2])
    blank_added = 0
    collapsed = 0
    prev_heading = False
    for i in range(start2, len(out)):
        line = out[i]
        if state2[i][0]:
            if prev_heading:
                final.append("")
                blank_added += 1
            final.append(line)
            prev_heading = False
            continue
        if not line.strip():
            if final and not final[-1].strip():
                collapsed += 1
                continue
            final.append("")
            prev_heading = False
            continue
        is_heading = bool(ATX.match(line))
        if is_heading and final and final[-1].strip():
            final.append("")
            blank_added += 1
        elif prev_heading and not is_heading:
            final.append("")
            blank_added += 1
        elif prev_heading and is_heading:
            final.append("")
            blank_added += 1
        final.append(line)
        prev_heading = is_heading
    if blank_added:
        changes.append(f"Línea vacía añadida alrededor de encabezados ({blank_added}).")
    if collapsed:
        changes.append(f"Líneas vacías repetidas colapsadas ({collapsed}).")

    # cerca abierta
    st3, still_open = scan_fences(final, split_front_matter(final)[1])
    if still_open:
        char, length = still_open[0], still_open[1]
        final.append(char * length)
        changes.append(f"Cerca de código abierta en la línea {still_open[2] + 1} cerrada al final del archivo; "
                       "verificar el punto de cierre correcto.")
    while final and not final[-1].strip():
        final.pop()
    result = "\n".join(final) + "\n" if final else ""
    if result != (text if text.endswith("\n") else text + "\n") and not changes:
        changes.append("Espaciado normalizado.")
    return result, changes


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description="Validación y normalización mecánica de Markdown.")
    ap.add_argument("file", help="archivo .md ('-' para stdin)")
    ap.add_argument("--dialect", choices=["portable", "commonmark", "gfm"], default="portable")
    ap.add_argument("--doc-type", default=None, help="tipo documental (por defecto, inferido del nombre)")
    ap.add_argument("--fix", action="store_true", help="aplica normalización mecánica; requiere --out")
    ap.add_argument("--out", help="archivo de salida para --fix (no se sobrescribe)")
    ap.add_argument("--json", action="store_true", help="salida JSON (valor por defecto)")
    ap.add_argument("--version", action="version", version=VERSION)
    args = ap.parse_args(argv)
    try:
        data = sys.stdin.buffer.read() if args.file == "-" else read_bytes(args.file)
    except OSError as exc:
        print(json.dumps({"ok": False, "error": f"No se pudo leer: {exc}"}, ensure_ascii=False))
        return 2
    try:
        text, enc, enc_warn = decode_bytes(data)
    except UnicodeError as exc:
        print(json.dumps({"ok": False, "error": f"Codificación no válida: {exc}"}, ensure_ascii=False))
        return 2
    path = None if args.file == "-" else args.file
    doc_type = args.doc_type or infer_doc_type(path)
    base_dir = os.path.dirname(os.path.abspath(path)) if path else None
    if args.fix:
        if not args.out:
            print(json.dumps({"ok": False, "error": "--fix requiere --out"}, ensure_ascii=False))
            return 2
        fixed, changes = normalize(text)
        try:
            fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            print(json.dumps({"ok": False, "error": f"{args.out} ya existe; no se sobrescribe."},
                             ensure_ascii=False))
            return 2
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(fixed)
        res = check_text(fixed, args.dialect, doc_type, os.path.dirname(os.path.abspath(args.out)), args.out)
        res.update({"fixed_to": args.out, "changes": changes})
    else:
        res = check_text(text, args.dialect, doc_type, base_dir, path)
    res["encoding"] = enc
    res["encoding_warnings"] = enc_warn
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
