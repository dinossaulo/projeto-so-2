# Simulador dos algoritmos de substituição de páginas FIFO, OTM e LRU.
#
# O programa recebe o caminho de um arquivo em que a primeira linha indica
# quantos quadros a memória RAM possui e as linhas seguintes formam a
# sequência de páginas referenciadas. Cada algoritmo percorre essa mesma
# sequência e conta quantas vezes uma página precisou ser carregada por não
# estar na memória, que é o que chamamos de falta de página.
#
# Discentes:
# - Diego Ribeiro Wanderley (20250017738)
# - Saulo Ramos Rodrigues (20250017818)

import sys
from collections import deque


# No FIFO, a página a ser substituída é sempre aquela que entrou na memória
# há mais tempo, independentemente de ter sido usada recentemente ou não.
# Por isso uma fila é suficiente: as páginas novas entram pelo final e,
# quando a memória está cheia, quem sai é a que está no início.
def fifo(quadros, refs):
    memoria, faltas = deque(), 0
    for p in refs:
        if p not in memoria:
            faltas += 1
            if len(memoria) == quadros:
                memoria.popleft()
            memoria.append(p)
    return faltas


# O algoritmo ótimo olha para o futuro, coisa que um sistema real não
# consegue fazer, e por isso serve como referência para comparar os outros.
# Enquanto houver quadros livres, a página simplesmente ocupa um deles. Quando
# a memória enche, cada página carregada é avaliada pela distância até o seu
# próximo uso, e a escolhida para sair é a que vai demorar mais a ser usada.
# Uma página que não aparece mais na sequência recebe a maior distância
# possível, já que retirá-la nunca vai causar uma nova falta.
def otm(quadros, refs):
    memoria, faltas = [], 0
    for i, p in enumerate(refs):
        if p in memoria:
            continue
        faltas += 1
        if len(memoria) < quadros:
            memoria.append(p)
            continue
        futuro = refs[i + 1 :]
        vitima = max(
            memoria, key=lambda q: futuro.index(q) if q in futuro else len(futuro)
        )
        memoria[memoria.index(vitima)] = p
    return faltas


# O LRU tenta se aproximar do ótimo usando o passado no lugar do futuro,
# partindo da ideia de que a página que ficou mais tempo sem ser usada é a
# que provavelmente vai continuar sem uso. A lista fica ordenada da página
# usada há mais tempo até a usada mais recentemente, de modo que, a cada
# acesso, a página vai para o final da lista, e quando é preciso liberar um
# quadro basta retirar a que está no início.
def lru(quadros, refs):
    memoria, faltas = [], 0
    for p in refs:
        if p in memoria:
            memoria.remove(p)
        else:
            faltas += 1
            if len(memoria) == quadros:
                memoria.pop(0)
        memoria.append(p)
    return faltas


# As linhas vazias são descartadas e as demais convertidas para inteiros, e
# assim o primeiro valor fica como a quantidade de quadros enquanto o
# restante forma a sequência de referências usada pelos três algoritmos.
with open(sys.argv[1]) as f:
    quadros, *refs = [int(linha) for linha in f if linha.strip()]

print("FIFO", fifo(quadros, refs))
print("OTM", otm(quadros, refs))
print("LRU", lru(quadros, refs))
