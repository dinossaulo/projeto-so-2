"""Leitura e validação do arquivo de entrada.

Formato da entrada (um inteiro por linha):

    primeira linha  -> quantidade de quadros disponíveis na RAM
    demais linhas   -> sequência de referências às páginas

Linhas vazias são ignoradas. Qualquer outro conteúdo é rejeitado com
``ErroDeEntrada`` e uma mensagem que indica a linha problemática.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Union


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
