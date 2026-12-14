# Ordenação adaptativa: como o Python ordena listas

Estudo, em português, de um dos algoritmos mais usados do mundo: o `list.sort()` do
Python. Ele nasceu em 2002 como **Timsort**, teve um bug achado por **prova formal**
em 2015, foi trocado em 2021 por uma política vinda de um artigo científico
(**Powersort**, de Munro & Wild) e ganhou na 3.15 um jeito novo de escolher o
tamanho dos blocos (**minrun de Pochmann**, de 2025).

Aqui o código do CPython é lido, explicado e reimplementado em Python puro, com testes
que conferem cada afirmação dos artigos. O porte do `list.sort()` faz **exatamente as
mesmas comparações, na mesma ordem**, que o `list.sort()` real do Python 3.13, 3.14 e 3.15
(ver [o capítulo 5](docs/05-galope-e-a-prova.md)).

## A pergunta do estudo

Todo mundo aprende que ordenar custa **O(n log n)**. Mas o `sort` do Python ordena uma
lista já ordenada em **n − 1 comparações**, e uma lista "quase ordenada" bem abaixo de
n log n. Qual é a conta certa?

A resposta dos artigos é **O(n + n·H)**, em que **H** é a *entropia* dos tamanhos dos
trechos que já vêm em ordem (os *runs*):

```
H = Σ (Lᵢ / n) · log₂(n / Lᵢ)
```

- lista já ordenada: 1 run, H = 0 → custo O(n);
- lista aleatória: n/minrun runs quase iguais (minrun entre 32 e 64), H ≈ log₂(n/minrun) → custo O(n log n), o clássico;
- no meio disso, tudo o que aparece no mundo real (dados acrescentados no fim de uma
  lista já ordenada, blocos ordenados colados etc.).

Nenhuma ordenação por merge de runs vizinhos custa menos que **n·H** (desigualdade de
Kraft). O Powersort garante no máximo **n·H + 2n** (Teorema 6 de Munro & Wild, 2018);
o Timsort pode chegar a **1,5·n·H** (Auger, Jugé, Nicaud & Pivoteau, 2018).

## O que tem aqui

| Arquivo | O que faz |
|---|---|
| [`ordenacao/runs.py`](ordenacao/runs.py) | acha os runs e calcula H e o limite n·H |
| [`ordenacao/politicas.py`](ordenacao/politicas.py) | simula Timsort, Powersort binário e de várias vias, Peeksort, Adaptive ShiversSort, α-merge e outras políticas. Calcula também o ótimo binário por programação dinâmica |
| [`ordenacao/minrun.py`](ordenacao/minrun.py) | minrun clássico (até a 3.14) e o de Pochmann (2025) |
| [`ordenacao/mergesort.py`](ordenacao/mergesort.py) | uma ordenação de verdade, estável, que conta comparações (sem galope, para comparar políticas) |
| [`ordenacao/cpython.py`](ordenacao/cpython.py) | porte fiel do `list.sort()` da 3.14, com galope, conferido comparação por comparação |
| [`experimentos/comparar_politicas.py`](experimentos/comparar_politicas.py) | gera [`docs/resultados.md`](docs/resultados.md) |
| [`experimentos/altura_pilha.py`](experimentos/altura_pilha.py) | compara quatro etapas da construção de de Gouw com o limite matemático e a correção de 2015 |
| [`tests/`](tests) | cada afirmação dos artigos vira um teste |

## Leitura guiada

1. [Decifrando o `listsort.txt` do CPython](docs/01-decifrando-o-listsort.md)
2. [O bug de 2015, achado por prova formal](docs/02-o-bug-de-2015.md)
3. [Powersort: a árvore de merges que cabe num laço](docs/03-powersort.md)
4. [minrun de 2025: equilíbrio perfeito sem sorte](docs/04-minrun-de-2025.md)
5. [Galope, e a prova de que o código foi decifrado](docs/05-galope-e-a-prova.md)
6. [Por que juntar vários runs de uma vez?](docs/06-por-que-juntar-varios-runs.md)
7. [Adaptive ShiversSort e α-merge](docs/07-shiverssort-e-alpha-merge.md)
8. [Resultados dos experimentos](docs/resultados.md)
9. [Referências](docs/referencias.md)

## Resultado principal (de `docs/resultados.md`)

Custo de merge dividido pelo custo ótimo (1,000 = perfeito):

| Entrada | Timsort 2002 | Timsort 2015 | Powersort | merge "em pares" |
|---|---:|---:|---:|---:|
| Tamanhos exponenciais | 1,089 | 1,072 | **1,019** | 1,116 |
| Fibonacci invertido | 1,073 | 1,073 | **1,000** | 1,910 |
| Um run gigante no começo | 1,009 | 1,009 | **1,001** | 7,246 |

E o galope, numa lista de 50.000 itens quase ordenada (50 trocas): 335.461 comparações
com o merge simples, **55.813** no `list.sort` real.

E o bug de 2015 não era raro: **5,4 %** de 10.000 sequências aleatórias de runs deixam a
pilha da regra antiga fora do invariante.

## Como rodar

```bash
python -m venv .venv
.venv/bin/pip install pytest          # no Windows: .venv\Scripts\pip install pytest
.venv/bin/python -m pytest            # testes
.venv/bin/python -m experimentos.comparar_politicas   # refaz docs/resultados.md
```

Sem dependências além do `pytest`. Python 3.10 ou mais novo.

## Linha do tempo

| Ano | O quê | Fonte |
|---|---|---|
| 2002 | Tim Peters cria o Timsort para o Python 2.3 | `Objects/listsort.txt` |
| 2015 | de Gouw et al. tentam provar o Timsort correto com a ferramenta KeY e acham o invariante quebrado; CPython corrige (issue 23515) | CAV 2015 |
| 2018 | Munro & Wild publicam Peeksort e Powersort; Auger et al. provam o pior caso do Timsort | ESA 2018 |
| 2021 | CPython troca a política de merge pelo Powersort (bpo-34561), lançado no 3.11 | commit `5cb4c67` |
| 2024 | runs "decrescentes" passam a aceitar empates; `binarysort` reescrito (3.13) | GH-116554, GH-116939 |
| 2025 | minrun de Stefan Pochmann (gh-135551), lançado na 3.15 (out/2026) | commit `2fc68e1` |

## Roteiro

A v0.6.0 conclui o roteiro inicial. Com nove trechos e 634 elementos, a regra
antiga deixa seis blocos na pilha onde o invariante permitiria no máximo cinco.
A regra corrigida deixa dois. O [capítulo 2](docs/02-o-bug-de-2015.md) explica
como medir a altura da pilha. [Histórico de versões](CHANGELOG.md)

## Licença

MIT. `ordenacao/cpython.py` e os trechos citados nos documentos derivam de
`Objects/listobject.c` e `Objects/listsort.txt` do CPython, © Python Software Foundation,
sob a PSF License 2.0.
