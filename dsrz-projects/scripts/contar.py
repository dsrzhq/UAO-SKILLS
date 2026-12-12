#!/usr/bin/env python3
"""Cuenta los caracteres de un texto y lo compara con un límite.

Uso: python3 -B contar.py --limite N [--utf16 | --bytes] [archivo]
Sin archivo, lee la entrada estándar. No recorta ni modifica el texto.

Modos:
  por defecto  codepoints: len(texto), con saltos de línea contados.
  --utf16      normaliza \\r\\n a \\n y cuenta unidades UTF-16.
  --bytes      bytes UTF-8, sin normalizar saltos de línea.

Salida: una línea "caracteres: X / N (modo: ...)".
Códigos: 0 si X <= N; 1 si X > N; 2 si hay error de uso.
"""

import argparse
import sys


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"error: {message}", file=sys.stderr)
        sys.exit(2)


def contar(datos: bytes, modo: str) -> int:
    if modo == "bytes":
        return len(datos)
    texto = datos.decode("utf-8")
    if modo == "utf16":
        texto = texto.replace("\r\n", "\n")
        return len(texto.encode("utf-16-le")) // 2
    return len(texto)


def main() -> int:
    parser = _Parser(description="Cuenta caracteres y compara con un límite.")
    parser.add_argument("--limite", type=int, required=True, help="límite N")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--utf16", action="store_true", help="unidades UTF-16")
    grupo.add_argument("--bytes", action="store_true", help="bytes UTF-8")
    parser.add_argument("archivo", nargs="?", help="archivo de texto; sin él, stdin")
    args = parser.parse_args()

    if args.limite < 0:
        parser.error("--limite debe ser un entero no negativo")

    modo = "utf16" if args.utf16 else "bytes" if args.bytes else "codepoints"
    try:
        if args.archivo:
            with open(args.archivo, "rb") as f:
                datos = f.read()
        else:
            datos = sys.stdin.buffer.read()
        total = contar(datos, modo)
    except FileNotFoundError:
        print(f"error: no existe el archivo {args.archivo}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    print(f"caracteres: {total} / {args.limite} (modo: {modo})")
    return 0 if total <= args.limite else 1


if __name__ == "__main__":
    sys.exit(main())
