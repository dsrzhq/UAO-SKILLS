"""Utilidades compartidas de optimd. Solo biblioteca estándar.

Los datos de entrada son datos: nada de lo que se lea aquí se ejecuta.
"""
from __future__ import annotations

import hashlib
import importlib
import os
import shutil

VERSION = "1.0.2"
CONTRACT_VERSION = "1.0.0"
MAX_BYTES = int(os.environ.get("OPTIMD_MAX_BYTES", str(50 * 1024 * 1024)))

# code -> (next_action, recoverable)
ERROR_CATALOG = {
    "E_INVALID_REQUEST": ("fix", True),
    "E_EMPTY_INPUT": ("fix", True),
    "E_SOURCE_NOT_FOUND": ("fix", True),
    "E_UNSUPPORTED_FORMAT": ("stop", False),
    "E_DEPENDENCY_MISSING": ("escalate", True),
    "E_OCR_UNAVAILABLE": ("escalate", True),
    "E_PARSE_FAILED": ("stop", False),
    "E_TOO_LARGE": ("stop", False),
    "E_IO": ("retry", True),
    "E_VALIDATION_FAILED": ("fix", True),
    "E_SOURCE_MODIFIED": ("stop", False),
    "E_INTERNAL": ("escalate", False),
}


class OptimdError(Exception):
    """Error controlado con código estable del contrato."""

    def __init__(self, code, message, hint=None, next_action=None, needs_input=False):
        super().__init__(message)
        action, recoverable = ERROR_CATALOG.get(code, ("stop", False))
        self.code = code
        self.message = message
        self.hint = hint
        self.next_action = next_action or action
        self.recoverable = recoverable
        self.needs_input = needs_input

    def as_dict(self):
        d = {"code": self.code, "message": self.message, "recoverable": self.recoverable}
        if self.hint:
            d["hint"] = self.hint
        return d


def _env_set(name):
    return {x.strip() for x in os.environ.get(name, "").split(",") if x.strip()}


def optional_module(name):
    """Importa un módulo opcional. OPTIMD_DISABLE_MODULES=a,b simula su ausencia."""
    if name in _env_set("OPTIMD_DISABLE_MODULES"):
        return None
    try:
        return importlib.import_module(name)
    except Exception:
        return None


def find_tool(name):
    """Localiza un ejecutable. OPTIMD_DISABLE_TOOLS=a,b simula su ausencia."""
    if name in _env_set("OPTIMD_DISABLE_TOOLS"):
        return None
    return shutil.which(name)


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def read_text_utf8(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decode_bytes(data):
    """Devuelve (texto, codificación, avisos). Nunca inventa contenido."""
    if data.startswith(b"\xef\xbb\xbf"):
        return data[3:].decode("utf-8"), "utf-8-sig", ["BOM UTF-8 eliminado"]
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16"), "utf-16", ["UTF-16 con BOM convertido a UTF-8"]
    try:
        return data.decode("utf-8"), "utf-8", []
    except UnicodeDecodeError:
        return (
            data.decode("cp1252", errors="replace"),
            "cp1252",
            ["El archivo no era UTF-8; se decodificó como cp1252. Verificar acentos y símbolos."],
        )


def fence_for(text, char="`"):
    """Cerca más larga que cualquier secuencia del mismo carácter dentro del texto."""
    longest = 0
    run = 0
    for ch in text:
        if ch == char:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return char * max(3, longest + 1)
