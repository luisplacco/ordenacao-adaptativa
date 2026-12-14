# Resultados

Gerado por `experimentos/comparar_politicas.py` (versão 0.6.0, Python 3.14). Sementes fixas: rodar de novo dá o mesmo resultado.

## 1. Custo de merge relativo ao ótimo

Cada célula é `custo da política / custo ótimo` (1,000 = perfeito). O ótimo vem da
programação dinâmica em `politicas.otimo`. H é a entropia dos tamanhos dos runs.
`powersort` usa o colapso final do CPython; `powersort_artigo`, o do Algoritmo 2 de Munro & Wild.

| Entrada | n | H (bits) | timsort_2002 | timsort_2015 | powersort | powersort_artigo | peeksort | adaptive_shiverssort | alpha_merge | pares | esquerda_para_direita |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Runs iguais (256 × 64) | 16.384 | 8,00 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 16,062 |
| Tamanhos uniformes 1..1000 (300 runs) | 164.257 | 8,00 | 1,029 | 1,029 | 1,006 | 1,006 | 1,003 | 1,017 | 1,066 | 1,066 | 18,594 |
| Exponencial, média 200 (300 runs) | 56.442 | 7,59 | 1,089 | 1,072 | 1,019 | 1,019 | 1,010 | 1,046 | 1,054 | 1,116 | 19,389 |
| Um gigante no fim (299 × 10 + 100.000) | 102.990 | 0,43 | 1,009 | 1,009 | 1,001 | 1,001 | 1,000 | 1,009 | 1,009 | 4,116 | 4,316 |
| Um gigante no começo (100.000 + 299 × 10) | 102.990 | 0,43 | 1,009 | 1,009 | 1,001 | 1,001 | 1,000 | 1,009 | 1,009 | 7,246 | 237,524 |
| Decrescente (fibonacci invertido) | 317.809 | 2,51 | 1,073 | 1,073 | 1,000 | 1,000 | 1,000 | 1,029 | 1,000 | 1,910 | 8,786 |
| Pequenos e grandes alternados | 150.450 | 7,26 | 1,043 | 1,043 | 1,000 | 1,000 | 1,000 | 1,044 | 1,043 | 1,043 | 18,087 |

## 2. Comparações numa ordenação de verdade

Número de chamadas a `<` feitas por `ordenacao.mergesort.ordenar` (sem galope),
com minrun clássico. A penúltima coluna é o `list.sort` do próprio interpretador (Powersort
com galope; `ordenacao/cpython.py` reproduz esse número exatamente). A última é a referência
n·log2(n) de um mergesort comum. Na entrada invertida o run decrescente é invertido inteiro.

| Entrada (n = 50.000) | runs | timsort_2002 | timsort_2015 | powersort | peeksort | adaptive_shiverssort | alpha_merge | `list.sort` real (com galope) | n·log2(n) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Aleatória | 1021 | 714.200 | 714.200 | 714.083 | 714.060 | 714.200 | 714.200 | **715.817** | 780.482 |
| Já ordenada | 1 | 49.999 | 49.999 | 49.999 | 49.999 | 49.999 | 49.999 | **49.999** | 780.482 |
| Invertida | 1 | 49.999 | 49.999 | 49.999 | 49.999 | 49.999 | 49.999 | **49.999** | 780.482 |
| Quase ordenada (50 trocas) | 100 | 353.782 | 353.782 | 335.461 | 330.144 | 375.303 | 383.171 | **55.813** | 780.482 |
| Dente de serra (blocos ordenados de tamanho variado) | 27 | 247.921 | 247.921 | 245.049 | 248.367 | 258.229 | 259.267 | **235.623** | 780.482 |
| Poucos valores distintos (0..9) | 1021 | 689.709 | 689.709 | 689.548 | 689.546 | 689.709 | 689.709 | **356.828** | 780.482 |

## 3. O bug de 2015, reproduzido

- Runs de entrada: `[120, 80, 25, 20, 30]`
- Primeiro merge feito pela regra antiga: `(25, 20)`
- Pilha depois de `merge_collapse`: `[120, 80, 45, 30]`
- Invariante quebrado na posição 0: 120 <= 80 + 45 = 125
- Com a correção de 2015: violações = `[]`

## 4. Com que frequência o bug aparece

- Sequências sorteadas: 10.000 (5 a 80 runs, todos com pelo menos 32 elementos)
- Com o invariante quebrado em algum momento (regra de 2002): **543** (5,4 %)
- Em que a pilha de 2002 ficou mais alta que a de 2015: 96
- Busca dirigida por uma entrada que estoure o limite de altura (`experimentos/busca_pilha_2002.py`): não achou, até 120 runs.

## 5. Custo do Powersort de várias vias

Cada célula soma os comprimentos dos runs produzidos por todos os merges.
As quatro colunas usam a mesma lista de comprimentos. A coluna de 2 vias
segue a árvore do artigo. Os números medem o volume de elementos processados
nos merges. Comparações, cópias físicas e tempo dependem da implementação.

| Entrada | 2 vias | 3 vias | 4 vias | 8 vias | custo de 4 / custo de 2 |
|---|---:|---:|---:|---:|---:|
| Runs iguais (256 × 64) | 131.072 | 83.584 | 65.536 | 49.152 | 50,0 % |
| Tamanhos uniformes 1..1000 (300 runs) | 1.340.873 | 868.639 | 694.578 | 496.464 | 51,8 % |
| Exponencial, média 200 (300 runs) | 446.125 | 294.435 | 240.742 | 170.574 | 54,0 % |
| Um gigante no fim (299 × 10 + 100.000) | 127.940 | 120.060 | 117.940 | 114.950 | 92,2 % |
| Um gigante no começo (100.000 + 299 × 10) | 127.940 | 120.060 | 117.940 | 114.950 | 92,2 % |
| Decrescente (fibonacci invertido) | 831.996 | 549.857 | 574.604 | 375.825 | 69,1 % |
| Pequenos e grandes alternados | 1.247.732 | 809.421 | 645.932 | 451.350 | 51,8 % |

## 6. Altura da pilha após os colapsos locais

Quatro etapas da construção de de Gouw et al., com trechos de pelo menos 32 elementos.
A medição ocorre depois de processar o último trecho e antes de juntar a pilha inteira.
O limite é a altura máxima compatível com o invariante para esse total de elementos.

| Trechos | Elementos | Limite pelo invariante | Regra de 2002 | Regra de 2015 |
|---:|---:|---:|---:|---:|
| 2 | 68 | 2 | 2 | 2 |
| 5 | 243 | 4 | 4 | 4 |
| 9 | 634 | 5 | 6 | 2 |
| 15 | 1458 | 7 | 8 | 5 |
