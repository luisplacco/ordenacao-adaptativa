# 1. Decifrando o `listsort.txt` do CPython

O `list.sort()` mora em dois arquivos do repositório [python/cpython](https://github.com/python/cpython):

- `Objects/listsort.txt`: o "diário de projeto" escrito pelo Tim Peters desde 2002 (≈ 960 linhas);
- `Objects/listobject.c`: o código em C (a parte da ordenação tem ≈ 1 500 linhas).

Lidos no commit `4227218` do `main` (10/12/2026), e nas tags `v2.7.9`, `v2.7.10`,
`v3.12.0`, `v3.13.0` e `v3.14.0` para comparar versões.

## O mapa do algoritmo

```
list.sort()
 └─ para cada trecho da lista, da esquerda para a direita:
     1. count_run()        acha o próximo run natural (crescente, ou decrescente → inverte)
     2. binarysort()       se o run é curto, estica até minrun com inserção binária
     3. found_new_run()    decide quais runs da pilha juntar agora   ← política de merge
     4. empilha o run
 └─ merge_force_collapse() junta o que sobrou
     cada merge: merge_lo() / merge_hi(), com galope (gallop_left/right)
```

Cada passo virou uma peça deste projeto:

| CPython | Aqui | Observação |
|---|---|---|
| `count_run` | `runs.achar_runs`, `mergesort._achar_runs_com_minrun` | versão "estrita" (até a 3.12) |
| `binarysort` | `mergesort._insercao_binaria` | estável: insere depois dos iguais |
| `merge_compute_minrun` / `minrun_next` | `minrun.minrun_classico` / `minrun.minruns_pochmann` | |
| `merge_collapse` (até 3.10) | `politicas.timsort_2002`, `timsort_2015` | as duas versões, lidas das tags |
| `powerloop` + `found_new_run` (3.11+) | `politicas.powerloop`, `politicas.powersort` | |
| `merge_force_collapse` | `politicas._colapso_final_cpython` | |
| `merge_lo`/`merge_hi` + galope | `mergesort._merge` | **sem galope** por enquanto |

## Cinco ideias que o documento explica

**1. Um run é uma vantagem, não um problema.** Dados reais costumam vir "meio
ordenados" (um log que cresce no fim, duas listas ordenadas coladas). O Timsort
aproveita isso: em vez de picar a lista em pedaços fixos, ele junta os runs que já
existem.

**2. Decrescente vira crescente.** Um run decrescente é invertido no lugar. Até a 3.12
só valia *estritamente* decrescente (`a > b`), porque inverter `[2, 1a, 1b]` trocaria a
ordem de `1a` e `1b` e quebraria a estabilidade. Na 3.13 (GH-116554) o Tim Peters
relaxou isso: trechos iguais dentro do run decrescente são invertidos antes, e a inversão
final do run inteiro devolve a ordem original "por mágica". Este projeto segue a regra
estrita, mais fácil de ler.

**3. Só comparações `<`.** O CPython só usa `__lt__`. Igualdade vira
`not (x < y) and not (y < x)`. Por isso, aqui, toda comparação passa por uma função
`menor(x, y)` que também conta quantas vezes foi chamada.

**4. Merge só entre vizinhos.** Para ser estável, nunca se junta A com C passando por
cima de B. A ordem dos merges forma uma árvore binária cujas folhas são os runs, na
ordem em que aparecem. O custo total é a soma, em cada folha, de
`tamanho × profundidade`, e é aí que entra a entropia (ver `docs/03-powersort.md`).

**5. A pilha precisa ser pequena.** Os runs pendentes ficam numa pilha de tamanho fixo
(`MAX_MERGE_PENDING`, 64 posições numa máquina de 64 bits). A política de merge tem que
garantir que essa pilha nunca estoure, e foi exatamente essa garantia que falhou em 2015.

## O que não está aqui (ainda)

- **Galope.** Quando um lado do merge "ganha" 7 vezes seguidas (`MIN_GALLOP`), o CPython
  passa a procurar com saltos exponenciais (1, 3, 7, 15...) em vez de andar um por um.
  Em dados com blocos grandes isso economiza muitas comparações. É o próximo passo do
  roteiro: com galope e as mesmas regras de run e minrun, o número de comparações daqui
  deve bater exatamente com o do `list.sort` do interpretador.
- **Comparações especializadas por tipo** (bpo-28685, 2018): se todos os itens são `int`
  ou `str`, o CPython pula a maquinaria genérica de comparação. Não muda o número de
  comparações, só o custo de cada uma.
