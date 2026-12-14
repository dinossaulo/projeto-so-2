#!/usr/bin/env python3
"""Ponto de entrada do simulador de substituição de páginas.

Uso:
    python main.py <arquivo_de_entrada>
    python main.py            # lê da entrada padrão (stdin)

Saída (uma linha por algoritmo, na ordem da especificação):
    FIFO <faltas>
    OTM <faltas>
    LRU <faltas>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulador import ErroDeEntrada, executar, ler_arquivo, ler_entrada


def _argumentos(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simula os algoritmos de substituição de páginas FIFO, OTM e LRU.",
    )
    parser.add_argument(
        "arquivo",
        nargs="?",
        type=Path,
        help="arquivo de entrada; se omitido, a entrada é lida da entrada padrão",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _argumentos(argv)

    try:
        entrada = ler_arquivo(args.arquivo) if args.arquivo else ler_entrada(sys.stdin)
    except ErroDeEntrada as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1

    print(executar(entrada))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
