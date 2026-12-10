# Resultados

Gerado por `experimentos/comparar_politicas.py` (versão 0.1.0, Python 3.14). Sementes fixas: rodar de novo dá o mesmo resultado.

## 1. Custo de merge relativo ao ótimo

Cada célula é `custo da política / custo ótimo` (1,000 = perfeito). O ótimo vem da
programação dinâmica em `politicas.otimo`. H é a entropia dos tamanhos dos runs.
`powersort` usa o colapso final do CPython; `powersort_artigo`, o do Algoritmo 2 de Munro & Wild.

| Entrada | n | H (bits) | timsort_2002 | timsort_2015 | powersort | powersort_artigo | pares | esquerda_para_direita |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Runs iguais (256 × 64) | 16,384 | 8.00 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 16.062 |
| Tamanhos uniformes 1..1000 (300 runs) | 164,257 | 8.00 | 1.029 | 1.029 | 1.006 | 1.006 | 1.066 | 18.594 |
| Exponencial, média 200 (300 runs) | 56,442 | 7.59 | 1.089 | 1.072 | 1.019 | 1.019 | 1.116 | 19.389 |
| Um gigante no fim (299 × 10 + 100 000) | 102,990 | 0.43 | 1.009 | 1.009 | 1.001 | 1.001 | 4.116 | 4.316 |
| Um gigante no começo (100 000 + 299 × 10) | 102,990 | 0.43 | 1.009 | 1.009 | 1.001 | 1.001 | 7.246 | 237.524 |
| Decrescente (fibonacci invertido) | 317,809 | 2.51 | 1.073 | 1.073 | 1.000 | 1.000 | 1.910 | 8.786 |
| Pequenos e grandes alternados | 150,450 | 7.26 | 1.043 | 1.043 | 1.000 | 1.000 | 1.043 | 18.087 |

## 2. Comparações numa ordenação de verdade

Número de chamadas a `<` feitas por `ordenacao.mergesort.ordenar` (sem galope),
com minrun clássico. A última coluna é a referência n·log2(n) de um mergesort comum.

| Entrada (n = 50 000) | runs | timsort_2002 | timsort_2015 | powersort | n·log2(n) |
|---|---:|---:|---:|---:|---:|
| Aleatória | 1021 | 714,200 | 714,200 | 714,083 | 780,482 |
| Já ordenada | 1 | 49,999 | 49,999 | 49,999 | 780,482 |
| Invertida | 1 | 49,999 | 49,999 | 49,999 | 780,482 |
| Quase ordenada (50 trocas) | 100 | 353,782 | 353,782 | 335,461 | 780,482 |
| Dente de serra (blocos ordenados de tamanho variado) | 27 | 247,921 | 247,921 | 245,049 | 780,482 |
| Poucos valores distintos (0..9) | 1021 | 689,709 | 689,709 | 689,548 | 780,482 |

## 3. O bug de 2015, reproduzido

- Runs de entrada: `[120, 80, 25, 20, 30]`
- Primeiro merge feito pela regra antiga: `(25, 20)`
- Pilha depois de `merge_collapse`: `[120, 80, 45, 30]`
- Invariante quebrado na posição 0: 120 <= 80 + 45 = 125
- Com a correção de 2015: violações = `[]`
