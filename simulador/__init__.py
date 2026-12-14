"""Simulador de algoritmos de substituição de páginas.

Disciplina: Sistemas Operacionais - UFPB/CI/DSSC - Semestre 2026.2
"""

from .algoritmos import ALGORITMOS, fifo, lru, otm
from .leitor import ErroDeEntrada, ler_entrada, ler_arquivo
from .simulador import executar, formatar_saida, simular

__all__ = [
    "ALGORITMOS",
    "ErroDeEntrada",
    "executar",
    "fifo",
    "formatar_saida",
    "ler_arquivo",
    "ler_entrada",
    "lru",
    "otm",
    "simular",
]
