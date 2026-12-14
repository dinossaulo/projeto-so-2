# Simulador de Algoritmos de Substituição de Páginas

Trabalho da disciplina de **Sistemas Operacionais** (UFPB/CI/DSSC — Semestre 2026.2).

Simula os algoritmos **FIFO**, **OTM** (Ótimo/Belady) e **LRU** e informa o
número de faltas de página de cada um.

## Requisitos

- Python 3.10 ou superior (testado com 3.14)
- Sem dependências externas

## Entrada

Um arquivo de texto com um inteiro por linha:

1. a primeira linha é a **quantidade de quadros** disponíveis na RAM;
2. as demais linhas são a **sequência de referências** às páginas.

Exemplo (`casos_de_teste/exemplo.txt`):

```
4
1
2
3
4
1
2
5
1
2
3
4
5
```

## Uso

```bash
python main.py casos_de_teste/exemplo.txt
```

Também é possível ler da entrada padrão:

```bash
python main.py < casos_de_teste/exemplo.txt
```

## Saída

Uma linha por algoritmo, no formato `SIGLA faltas`:

```
FIFO 10
OTM 6
LRU 8
```

## Testes

```bash
python -m unittest discover -s tests -t . -v
```

Os testes cobrem:

- o exemplo e os três casos de teste da especificação;
- casos de borda (sequência vazia, um quadro, quadros suficientes,
  quadros insuficientes, parâmetros inválidos);
- leitura/validação do arquivo e mensagens de erro;
- formato da saída e execução ponta a ponta (arquivo e stdin).

## Estrutura

```
.
├── main.py                     # interface de linha de comando
├── simulador/
│   ├── __init__.py
│   ├── algoritmos.py           # FIFO, OTM e LRU
│   ├── leitor.py               # leitura e validação da entrada
│   └── simulador.py            # execução e formatação da saída
├── tests/
│   ├── test_algoritmos.py
│   └── test_simulador.py
├── casos_de_teste/
│   ├── exemplo.txt
│   ├── caso1.txt
│   ├── caso2.txt
│   └── caso3.txt
└── README.md
```

## Algoritmos

- **FIFO** — substitui a página que está há mais tempo na memória (fila).
- **OTM** — substitui a página cujo próximo uso está mais distante no futuro;
  páginas que nunca mais serão usadas são escolhidas primeiro.
- **LRU** — substitui a página usada há mais tempo, atualizando a ordem a
  cada acesso.
# projeto-so-2
