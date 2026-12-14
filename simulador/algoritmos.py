"""Algoritmos de substituição de páginas: FIFO, OTM e LRU.

Todos os algoritmos recebem a quantidade de quadros e a sequência de
referências e devolvem o número de faltas de página (page faults).

Convenções adotadas:
    * Cada página referenciada que não está na memória gera uma falta,
      inclusive quando ainda existem quadros livres.
    * A sequência de referências é percorrida uma única vez.
    * As funções são puras: não alteram a lista recebida.
"""

from __future__ import annotations

from collections import OrderedDict, deque
from typing import Callable, Dict, Iterable, List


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
