"""Execução dos três algoritmos e formatação da saída."""

from __future__ import annotations

from typing import Dict, Iterable, Mapping

from .algoritmos import ALGORITMOS
from .leitor import Entrada, ler_arquivo, ler_entrada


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


__all__ = [
    "Entrada",
    "executar",
    "formatar_saida",
    "ler_arquivo",
    "ler_entrada",
    "simular",
]
