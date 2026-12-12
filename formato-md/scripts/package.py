#!/usr/bin/env python3
"""package.py - empaqueta una skill en un ZIP reproducible y lo verifica.

Uso: package.py DIRECTORIO_SKILL DIRECTORIO_SALIDA [--checksum]

Genera <name>-<version>.zip con la carpeta de la skill como raíz del ZIP. Excluye cachés,
archivos temporales, otros ZIP y cualquier archivo con posibles credenciales (aborta si
detecta alguna). No sobrescribe un ZIP existente. Solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdcheck  # noqa: E402
from _common import read_bytes, read_text_utf8, sha256_file  # noqa: E402

EXCLUDE_DIRS = {"__pycache__", ".git", ".pytest_cache", "_dist", ".venv", "node_modules", ".mypy_cache"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db", ".env", "desktop.ini"}
EXCLUDE_SUFFIXES = (".pyc", ".pyo", ".zip", ".tmp", ".optimd-backup", ".optimd-tmp", ".swp")


def collect(skill_dir):
    files = []
    for root, dirs, names in os.walk(skill_dir):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)
        for n in sorted(names):
            if n in EXCLUDE_NAMES or n.endswith(EXCLUDE_SUFFIXES):
                continue
            files.append(os.path.join(root, n))
    return files


def scan_secrets(files):
    hits = []
    for f in files:
        try:
            text = read_text_utf8(f)
        except (UnicodeDecodeError, OSError):
            continue
        for name, rx in mdcheck.SECRET_PATTERNS:
            if rx.search(text):
                hits.append((f, name))
    return hits


def verify_zip(path, name):
    """Devuelve lista de problemas (vacía si el paquete es válido)."""
    problems = []
    with zipfile.ZipFile(path) as zf:
        bad = zf.testzip()
        if bad:
            problems.append(f"entrada corrupta: {bad}")
        names = zf.namelist()
        for n in names:
            if n.startswith("/") or ".." in n.split("/") or "\\" in n:
                problems.append(f"ruta peligrosa: {n}")
            if not n.startswith(name + "/"):
                problems.append(f"fuera de la carpeta raíz: {n}")
            if any(p in n for p in ("__pycache__", ".DS_Store", ".git/")) or n.endswith((".pyc", ".zip")):
                problems.append(f"archivo excluido presente: {n}")
        if f"{name}/SKILL.md" not in names:
            problems.append("falta SKILL.md en la raíz de la skill")
    return problems


def build(skill_dir, out_dir, checksum=False):
    skill_dir = os.path.abspath(skill_dir)
    name = os.path.basename(skill_dir)
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        raise SystemExit(f"No existe {skill_md}")
    lines = read_text_utf8(skill_md).split("\n")
    fm, _ = mdcheck.split_front_matter(lines)
    meta = mdcheck.parse_front_matter(fm or [])
    version = (meta.get("metadata") or {}).get("version") or "0.0.0"
    files = collect(skill_dir)
    hits = scan_secrets(files)
    if hits:
        raise SystemExit("Posibles credenciales; empaquetado cancelado: " +
                         "; ".join(f"{os.path.relpath(f, skill_dir)} ({n})" for f, n in hits))
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, f"{name}-{version}.zip")
    if os.path.exists(target):
        raise SystemExit(f"{target} ya existe; no se sobrescribe. Incrementa la versión o elige otro directorio.")
    tmp = target + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            rel = os.path.relpath(f, skill_dir).replace(os.sep, "/")
            info = zipfile.ZipInfo(f"{name}/{rel}", date_time=(1980, 1, 1, 0, 0, 0))
            executable = rel.endswith((".sh",)) or (rel.endswith(".py") and read_bytes(f)[:2] == b"#!")
            info.external_attr = (0o755 if executable else 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, read_bytes(f))
    problems = verify_zip(tmp, name)
    if problems:
        os.remove(tmp)
        raise SystemExit("Paquete inválido: " + "; ".join(problems))
    os.rename(tmp, target)
    digest = sha256_file(target)
    if checksum:
        with open(target + ".sha256", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"{digest}  {os.path.basename(target)}\n")
    return {"zip": target, "name": name, "version": version, "files": len(files), "sha256": digest}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Empaqueta una skill en un ZIP reproducible.")
    ap.add_argument("skill_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--checksum", action="store_true", help="escribe también <zip>.sha256")
    args = ap.parse_args(argv)
    print(json.dumps(build(args.skill_dir, args.out_dir, args.checksum), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
