#!/usr/bin/env python3
"""fidelity.py - compara un documento original con su versión y reporta pérdidas.

Comprueba que se conserven URLs, correos, rutas, cifras y fechas, bloques de código,
código en línea y vocabulario. Es una señal objetiva para QA-01/QA-04; no sustituye
la revisión semántica.

Uso: fidelity.py ORIGINAL RESULTADO [--min-retention 0.0] [--json]
Código de salida: 0 sin pérdidas detectadas, 1 con pérdidas, 2 error de uso/E/S.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import VERSION, decode_bytes, read_bytes  # noqa: E402

URL = re.compile(r"https?://[^\s)>\]\"'`]+")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PATH = re.compile(r"(?<![\w:/])(?:~|\.{1,2})?(?:/[\w.@%+\-]+){2,}/?|[A-Za-z]:\\(?:[\w.\- ]+\\?)+")
NUMBER = re.compile(r"(?<![\w.])\d[\d.,:/\-]*\d(?![\w])|(?<![\w.])\d{2,}(?![\w])")
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})[^\n]*\n(.*?)^ {0,3}\2[`~]*[ \t]*$", re.S | re.M)
INLINE = re.compile(r"(`+)([^`\n]+?)\1")
WORD = re.compile(r"[^\W\d_]{4,}", re.UNICODE)


def _strip_trailing(block):
    return "\n".join(ln.rstrip() for ln in block.strip("\n").split("\n"))


def extract_items(text):
    text = text.replace("\r\n", "\n")
    blocks = [_strip_trailing(m.group(3)) for m in FENCE.finditer(text)]
    prose = FENCE.sub("", text)
    inline = [m.group(2).strip() for m in INLINE.finditer(prose)]
    urls = {u.rstrip(".,;:") for u in URL.findall(text)}
    emails = set(EMAIL.findall(text))
    paths = {p.rstrip(".,;:") for p in PATH.findall(text)}
    numbers = set(NUMBER.findall(prose))
    # los números dentro de URLs o rutas se comprueban con ellas
    numbers = {n for n in numbers if not any(n in u for u in urls | paths)}
    words = {w.lower() for w in WORD.findall(re.sub(URL, " ", prose))}
    return {"code_blocks": blocks, "inline_code": inline, "urls": urls, "emails": emails,
            "paths": paths, "numbers": numbers, "words": words}


def _squash(s):
    return re.sub(r"\s+", "", s)


def compare(original, result, min_retention=0.0):
    a, b = extract_items(original), extract_items(result)
    result_flat = _squash(result)
    missing = {
        "code_blocks": [blk for blk in a["code_blocks"] if _squash(blk) not in result_flat],
        "inline_code": sorted({c for c in a["inline_code"] if c not in result}),
        "urls": sorted(u for u in a["urls"] if u not in result),
        "emails": sorted(e for e in a["emails"] if e not in result),
        "paths": sorted(p for p in a["paths"] if p not in result),
        "numbers": sorted(n for n in a["numbers"] if n not in result),
    }
    wa, wb = a["words"], b["words"]
    retention = (len(wa & wb) / len(wa)) if wa else 1.0
    added_words = len(wb - wa)
    losses = {k: v for k, v in missing.items() if v}
    status = "ok"
    if losses or retention < min_retention:
        status = "loss_detected"
    return {
        "status": status,
        "word_retention": round(retention, 4),
        "new_words": added_words,
        "missing": {k: (v if k != "code_blocks" else [x[:120] for x in v]) for k, v in losses.items()},
        "counts": {k: (len(a[k]) if k != "words" else len(wa)) for k in a},
        "checker_version": VERSION,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compara original y resultado: ¿se perdió información?")
    ap.add_argument("original")
    ap.add_argument("result")
    ap.add_argument("--min-retention", type=float, default=0.0,
                    help="retención mínima de vocabulario (0-1); 0 desactiva el umbral")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        orig = decode_bytes(read_bytes(args.original))[0]
        res = decode_bytes(read_bytes(args.result))[0]
    except OSError as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False))
        return 2
    out = compare(orig, res, args.min_retention)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
