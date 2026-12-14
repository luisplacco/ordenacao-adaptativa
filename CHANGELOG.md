# Histórico de versões

## 0.6.0 (14/12/2026)

- Quatro etapas da construção de de Gouw et al. no simulador de comprimentos,
  com o mesmo mínimo de 32 usado na busca em feixe. A seção 6 dos resultados
  compara a altura após os colapsos locais com o limite pelo invariante.
- Teste de regressão para distinguir o pico ao empilhar da altura após o colapso.
  O capítulo 2 demonstra a diferença num caso de nove trechos.

## 0.5.0 (14/12/2026)

- Multiway Powersort simulado para qualquer k inteiro a partir de 2. A ordem de merges
  foi conferida contra a árvore recursiva do artigo. A tabela compara 2, 3, 4 e 8 vias
  nas mesmas sete famílias de runs.
- Adaptive ShiversSort e α-merge com α = 7/4 incluídos no simulador e na ordenação
  estável em Python. A comparação usa o ótimo binário para o custo e conta chamadas a
  `<` ao ordenar dados.
- Capítulos 6 e 7 com as regras das três políticas, as referências e os limites do experimento.

## 0.4.0 (10/12/2026)

- Porte conferido rodando no **Python 3.13.17** e no **3.15.3** (além do 3.14.6). Na 3.15,
  com o minrun de Pochmann: mesma sequência
  de comparações do `list.sort` real; com o minrun antigo, diverge (prova de que a 3.15
  usa a regra nova). Os textos que tratavam a 3.15 como futura foram corrigidos.
- Números no padrão brasileiro nos resultados e documentos (16.384; 1,089).
- Capítulo 2 alinhado ao que os autores de 2015 descrevem (gerador de runs curtos até o
  Java travar com `ArrayIndexOutOfBoundsException`; correção conferindo 4 runs; KeY).
- Atribuição à Python Software Foundation no porte e na licença.

## 0.3.0 (10/12/2026)

- Peeksort (Munro & Wild, Algoritmo 1) no simulador e na ordenação de verdade, com o
  Teorema 2 como teste. Achado: o limite do teorema só vale para n >= 2.
- Seção 4 dos resultados: 5,4 % de 10.000 sequências aleatórias de runs quebram o
  invariante com a regra de 2002.
- `experimentos/busca_pilha_2002.py`: busca em feixe por um estouro da pilha;
  resultado negativo até 120 runs, documentado no capítulo 2.

## 0.2.0 (10/12/2026)

- `ordenacao/cpython.py`: porte fiel do `list.sort()` do CPython 3.14 (runs com
  empates da 3.13, inserção binária, galope com `min_gallop` adaptativo, `merge_lo`,
  `merge_hi`, `merge_at`, Powersort).
- `tests/test_cpython.py`: 69 casos em que o porte faz a mesma sequência de
  comparações e deixa os objetos na mesma ordem que o `list.sort` real (rodado na
  3.14.6; as funções da 3.13.0 são idênticas, conferido no código-fonte).
- Resultados: coluna com as comparações do `list.sort` real; o galope economiza 83 %
  numa lista quase ordenada e custa 0,2 % a mais numa aleatória.
- Capítulo 5: galope, e como o porte foi conferido.

## 0.1.0 (10/12/2026)

- Simulador de políticas de merge: Timsort 2002 (com o bug), Timsort 2015, Powersort
  (colapso final do CPython e do artigo), duas ingênuas e a ótima (Knuth, O(r²)).
- `powerloop` do CPython reimplementado e conferido contra a definição com frações.
- minrun clássico e o de Pochmann (2025), com as quatro promessas do `listsort.txt`
  conferidas para n de 1 a 20.000.
- Ordenação estável em Python puro (sem galope) que conta comparações.
- Bug de 2015 reproduzido com o exemplo de de Gouw et al.
- Teorema 6 de Munro & Wild (custo ≤ n·H + 2n) como teste.
- Documentos em português: leitura guiada do CPython, bug de 2015, Powersort, minrun.
