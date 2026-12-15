#!/usr/bin/env python3
"""Simulador de algoritmos de substituição de páginas: FIFO, OTM e LRU.

Disciplina: Sistemas Operacionais - UFPB/CI/DSSC - Semestre 2026.2

Uso:
    python main.py <arquivo_de_entrada>
    python main.py            # lê da entrada padrão (stdin)

Saída (uma linha por algoritmo, na ordem da especificação):
    FIFO <faltas>
    OTM <faltas>
    LRU <faltas>

Formato da entrada (um inteiro por linha):
    primeira linha  -> quantidade de quadros disponíveis na RAM
    demais linhas   -> sequência de referências às páginas

Linhas vazias são ignoradas. Qualquer outro conteúdo é rejeitado com
``ErroDeEntrada`` e uma mensagem que indica a linha problemática.
"""

from __future__ import annotations

import argparse
import sys
from collections import OrderedDict, deque
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Mapping, Union


# ---------------------------------------------------------------------------
# Leitura e validação da entrada
# ---------------------------------------------------------------------------


class ErroDeEntrada(ValueError):
    """Entrada inválida (arquivo ausente, linha não numérica, etc.)."""


@dataclass(frozen=True)
class Entrada:
    """Entrada já validada do simulador."""

    quadros: int
    referencias: List[int]


def _inteiro(linha: str, numero_da_linha: int) -> int:
    try:
        return int(linha.strip())
    except ValueError as exc:
        raise ErroDeEntrada(
            f"linha {numero_da_linha}: esperado um número inteiro, "
            f"encontrado {linha.strip()!r}"
        ) from exc


def ler_entrada(linhas: Iterable[str]) -> Entrada:
    """Converte linhas de texto na entrada validada do simulador."""
    valores: List[int] = []

    for numero_da_linha, linha in enumerate(linhas, start=1):
        if not linha.strip():
            continue
        valores.append(_inteiro(linha, numero_da_linha))

    if not valores:
        raise ErroDeEntrada("entrada vazia: informe a quantidade de quadros")

    quadros, referencias = valores[0], valores[1:]

    if quadros <= 0:
        raise ErroDeEntrada(
            f"a quantidade de quadros deve ser maior que zero (recebido {quadros})"
        )

    return Entrada(quadros=quadros, referencias=referencias)


def ler_arquivo(caminho: Union[str, Path]) -> Entrada:
    """Lê e valida um arquivo de entrada."""
    caminho = Path(caminho)

    try:
        texto = caminho.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ErroDeEntrada(f"arquivo não encontrado: {caminho}") from exc
    except OSError as exc:
        raise ErroDeEntrada(f"não foi possível ler {caminho}: {exc}") from exc

    return ler_entrada(texto.splitlines())


# ---------------------------------------------------------------------------
# Algoritmos de substituição de páginas
#
# Todos os algoritmos recebem a quantidade de quadros e a sequência de
# referências e devolvem o número de faltas de página (page faults).
#
# Convenções adotadas:
#     * Cada página referenciada que não está na memória gera uma falta,
#       inclusive quando ainda existem quadros livres.
#     * A sequência de referências é percorrida uma única vez.
#     * As funções são puras: não alteram a lista recebida.
# ---------------------------------------------------------------------------


def _validar(quadros: int, referencias: Iterable[int]) -> List[int]:
    """Valida os parâmetros e devolve a sequência como lista."""
    if quadros <= 0:
        raise ValueError("a quantidade de quadros deve ser maior que zero")
    return list(referencias)


def fifo(quadros: int, referencias: Iterable[int]) -> int:
    """First-In, First-Out.

    Substitui a página que está há mais tempo na memória. A fila guarda as
    páginas na ordem em que foram carregadas.
    """
    refs = _validar(quadros, referencias)
    memoria: deque[int] = deque()
    faltas = 0

    for pagina in refs:
        if pagina in memoria:
            continue
        faltas += 1
        if len(memoria) == quadros:
            memoria.popleft()
        memoria.append(pagina)

    return faltas


def otm(quadros: int, referencias: Iterable[int]) -> int:
    """Ótimo (Belady).

    Substitui a página cujo próximo uso está mais distante no futuro.
    Páginas que nunca mais serão usadas têm distância infinita e são as
    primeiras candidatas à substituição.
    """
    refs = _validar(quadros, referencias)
    memoria: List[int] = []
    faltas = 0

    for indice, pagina in enumerate(refs):
        if pagina in memoria:
            continue

        faltas += 1
        if len(memoria) < quadros:
            memoria.append(pagina)
            continue

        futuro = refs[indice + 1 :]

        # Para cada página na memória, a distância até o próximo uso.
        # Se a página não aparece no futuro, a distância é infinita.
        vítima = memoria[0]
        maior_distancia = -1
        for candidata in memoria:
            try:
                distancia = futuro.index(candidata)
            except ValueError:
                distancia = float("inf")
            if distancia == float("inf"):
                vítima = candidata
                break
            if distancia > maior_distancia:
                maior_distancia = distancia
                vítima = candidata

        memoria[memoria.index(vítima)] = pagina

    return faltas


def lru(quadros: int, referencias: Iterable[int]) -> int:
    """Least Recently Used.

    Substitui a página usada há mais tempo. O ``OrderedDict`` mantém as
    páginas da menos recentemente usada para a mais recentemente usada.
    """
    refs = _validar(quadros, referencias)
    memoria: "OrderedDict[int, None]" = OrderedDict()
    faltas = 0

    for pagina in refs:
        if pagina in memoria:
            memoria.move_to_end(pagina)  # marca como recentemente usada
            continue

        faltas += 1
        if len(memoria) == quadros:
            memoria.popitem(last=False)  # remove a menos recentemente usada
        memoria[pagina] = None

    return faltas


# Ordem de exibição exigida pela especificação.
ALGORITMOS: Dict[str, Callable[[int, Iterable[int]], int]] = {
    "FIFO": fifo,
    "OTM": otm,
    "LRU": lru,
}


# ---------------------------------------------------------------------------
# Execução dos algoritmos e formatação da saída
# ---------------------------------------------------------------------------


def simular(quadros: int, referencias: Iterable[int]) -> Dict[str, int]:
    """Executa FIFO, OTM e LRU e devolve as faltas de página de cada um."""
    refs = list(referencias)
    return {nome: algoritmo(quadros, refs) for nome, algoritmo in ALGORITMOS.items()}


def formatar_saida(faltas: Mapping[str, int]) -> str:
    """Formata o resultado no padrão ``SIGLA quantidade`` por linha."""
    return "\n".join(f"{nome} {quantidade}" for nome, quantidade in faltas.items())


def executar(entrada: Entrada) -> str:
    """Simula uma entrada já lida e devolve a saída formatada."""
    return formatar_saida(simular(entrada.quadros, entrada.referencias))


# ---------------------------------------------------------------------------
# Interface de linha de comando
# ---------------------------------------------------------------------------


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


__all__ = [
    "ALGORITMOS",
    "Entrada",
    "ErroDeEntrada",
    "executar",
    "fifo",
    "formatar_saida",
    "ler_arquivo",
    "ler_entrada",
    "lru",
    "main",
    "otm",
    "simular",
]


if __name__ == "__main__":
    raise SystemExit(main())
