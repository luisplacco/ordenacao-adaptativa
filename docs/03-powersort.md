# 3. Powersort: a árvore de merges que cabe num laço

## O problema, em uma frase

Dados os tamanhos dos runs L₁, L₂, …, Lᵣ, em que ordem juntar vizinhos para gastar o
mínimo? O custo de uma ordem é a soma dos tamanhos de cada merge, que é o mesmo que

```
custo = Σ Lᵢ · (profundidade da folha i na árvore de merges)
```

Isso é o problema da **árvore de busca alfabética ótima** (as folhas não podem mudar de
ordem). Dá para resolver exatamente com programação dinâmica (`politicas.otimo`), mas
em tempo O(r²) e conhecendo **todos** os runs antes de começar. Uma ordenação precisa
decidir na hora, run a run, com memória O(log n).

## A ideia de Munro & Wild (2018)

Pense nos runs como intervalos lado a lado em [0, n). Em vez de construir a árvore
ótima, o Powersort usa a árvore **ideal** que você teria se partisse o intervalo [0, n)
sempre ao meio: 1/2, depois 1/4 e 3/4, depois 1/8, 3/8...

Para cada fronteira entre dois runs vizinhos, calcula-se a **potência**: a
profundidade, nessa árvore ideal, do primeiro corte que separa os pontos médios dos
dois runs. Formalmente, é o menor L tal que o intervalo

```
( (s₁ + n₁/2) / n ,  (s₂ + n₂/2) / n ]
```

contém um número da forma J / 2^L. Na prática: escreva os dois pontos médios em
binário (0,1011…); a potência é a posição do primeiro bit diferente.

```python
>>> from ordenacao.politicas import powerloop
>>> powerloop(0, 50, 50, 100)   # fronteira no meio exato: raiz da árvore
1
>>> powerloop(0, 25, 25, 100)   # fronteira em 1/4
2
```

Depois a regra é curta: ao achar um run novo, calcule a potência da fronteira entre ele
e o run do topo; **junte os runs da pilha enquanto o de baixo tiver potência maior**.
Na pilha, as potências ficam sempre estritamente decrescentes do topo para o fundo:
o run do topo é o que está mais fundo na árvore ideal (teste `test_powersort_mantem_potencias_decrescentes_na_pilha`).

## Como o CPython calcula a potência

O artigo usa uma conta O(1) com "contar zeros à esquerda" e divisão num inteiro com o
dobro de bits. O CPython não tem isso de forma portátil, então o `powerloop` faz a
divisão binária **um bit por vez**, só com comparações, subtrações e deslocamentos.
Como cada run tem pelo menos minrun elementos, esse laço quase não pesa.

Este projeto reimplementa o `powerloop` e o confere contra a definição com frações
exatas (`potencia_pela_definicao`) em 3 000 casos aleatórios.

## As garantias, testadas

| Afirmação | Fonte | Teste |
|---|---|---|
| nenhuma política custa menos que n·H | desigualdade de Kraft | `test_custo_nunca_abaixo_de_nH` |
| a programação dinâmica é o mínimo | definição | `test_otimo_eh_o_menor_de_todos` |
| Powersort custa no máximo n·H + 2n | Munro & Wild, Teorema 6 | `test_teorema_6_munro_wild_powersort_custo_ate_nH_mais_2n` |

Detalhe: no texto do Teorema 6 o limite aparece como "ℋ(L₁/n, …) + 2n"; pelo
Teorema 2 (Peeksort) e pela prova, o termo da entropia é multiplicado por n. O teste
usa n·H + 2n, com o colapso final do artigo (`final="artigo"`), que sempre junta os dois
do topo. O CPython usa no fim o `merge_force_collapse`, um pouco diferente; os dois
são comparados em `docs/resultados.md`.

## O irmão: Peeksort

O mesmo artigo traz o **Peeksort** (Algoritmo 1), que chega à mesma ideia de cima para
baixo: olha o trecho inteiro, corta na fronteira entre runs **mais próxima do meio**,
resolve cada metade e junta. É o mergesort recursivo de livro, com uma só mudança: o
corte não é no meio exato, é na fronteira de run mais próxima dele.

O Teorema 2 do artigo garante custo ≤ n·H + 2n − (r + 2), e virou o teste
`test_teorema_2_munro_wild_peeksort`. **Achado do teste:** com um único run de tamanho 1
o limite dá −1 (e o custo é 0), então o enunciado só vale de n ≥ 2 em diante. É um caso de
borda sem importância prática, mas mostra por que vale transformar teorema em teste.

Por que o CPython ficou com o Powersort? Uma razão provável: o Peeksort decide de cima
para baixo, recursivamente, enquanto o Powersort decide run a run, da esquerda para a
direita, que é como o Timsort já funcionava. Assim a troca no CPython mexeu só na função
que decide os merges (`merge_collapse` deu lugar a `found_new_run` + `powerloop`).

Nos experimentos os dois ficam colados (tabela 1 de [`resultados.md`](resultados.md));
o Peeksort às vezes um pouco melhor, porque olha o trecho inteiro.

## Uma curiosidade do listsort.txt

Segundo o Tim Peters, de todas as alternativas que ele viu na literatura, o Powersort é
a única sempre ótima para 3 runs: para A, B, C, o melhor é juntar primeiro o menor
entre A e C com o B.
