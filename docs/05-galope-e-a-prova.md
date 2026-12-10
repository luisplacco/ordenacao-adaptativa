# 5. Galope, e a prova de que o código foi decifrado

## A prova

`ordenacao/cpython.py` é um porte, função por função, do `list.sort()` do CPython 3.14
(`count_run`, `binarysort`, `gallop_left`, `gallop_right`, `merge_lo`, `merge_hi`,
`merge_at`, `found_new_run`, `merge_force_collapse`).

O teste `tests/test_cpython.py` embrulha cada item num objeto que **anota cada chamada
a `__lt__`** (quem foi comparado com quem). Os dois lados ordenam cópias iguais da
mesma entrada e o teste exige:

1. o mesmo número de comparações;
2. **a mesma sequência de pares comparados**, na mesma ordem;
3. a mesma ordem final dos objetos (inclusive entre iguais, ou seja, a mesma estabilidade).

São 34 entradas (aleatórias, ordenadas, invertidas, cheias de empates, em blocos,
`reverse=True`, com `key=`), 69 casos ao todo, e todos batem rodando no **Python 3.13.17**,
no **3.14.6** e no **3.15.3** (10/12/2026).

- **3.15:** comparando as tags, a única mudança na ordenação é o minrun de Pochmann
  (capítulo 4). Na 3.15 o teste usa `minrun="pochmann"`. E a prova funciona ao contrário
  também: numa lista aleatória de 5.000 itens, o porte com o minrun **antigo** faz 55.079
  comparações contra 55.003 do `list.sort` da 3.15; com o minrun novo, 55.003, iguais.
  Ou seja, o teste confirma na prática que a 3.15 usa a regra nova.
- **3.13:** além de rodar, comparei o código-fonte: das funções usadas na ordenação, só o
  `count_run` muda entre `v3.13.0` e `v3.14.0`, e a mudança é a correção de um erro de
  digitação num comentário.

**O teste não passa por acaso.** Trocando uma única constante do porte
(`MIN_GALLOP` de 7 para 8), a sequência deixa de bater nas entradas em que o galope
entra em ação (numa lista em dente de serra: 31.244 comparações no `list.sort` real
contra 31.243 no porte sabotado).

## O que é o galope

No merge comum, cada passo compara o primeiro de A com o primeiro de B e copia o menor.
Se A tem 1.000 elementos todos menores que o primeiro de B, isso custa 1.000 comparações
para descobrir uma coisa só: "A inteiro vem antes".

O galope troca isso por uma **busca exponencial**: compara nas posições 0, 1, 3, 7, 15,
31… até passar do ponto, e depois faz uma busca binária no último intervalo. Achar a
posição certa num bloco de tamanho k custa cerca de 2·log₂ k comparações em vez de k.

Mas galopar em dados aleatórios é desperdício (o bloco "ganhador" tem tamanho 1 ou 2).
Então o Timsort só entra no galope depois que um lado ganha **`min_gallop` vezes
seguidas** (começa em `MIN_GALLOP` = 7), e ajusta esse limite sozinho:

- cada rodada de galope que compensou **baixa** o limite em 1 (galopa mais cedo da próxima vez);
- sair do galope **sobe** o limite em 1 (fica mais difícil voltar).

O `min_gallop` fica guardado de um merge para o outro, para a lista inteira. É uma
pequena "memória" de como os dados se comportam.

## Mais dois truques do `merge_at`

Antes de juntar A e B, o CPython faz duas buscas com galope:

1. onde o **primeiro de B** entraria em A: tudo o que vem antes já está no lugar;
2. onde o **último de A** entraria em B: tudo o que vem depois também.

Só o miolo é juntado. E se o que sobrou de A for menor que o de B usa-se `merge_lo`
(copia A para fora e anda da esquerda), senão `merge_hi` (copia B e anda da direita).
A memória extra é sempre o menor dos dois lados.

## Quanto isso economiza

Da tabela 2 de [`resultados.md`](resultados.md), com n = 50.000:

| Entrada | merge simples (Powersort) | `list.sort` real | economia |
|---|---:|---:|---:|
| Quase ordenada (50 trocas) | 335.461 | 55.813 | 83 % |
| Poucos valores distintos (0..9) | 689.548 | 356.828 | 48 % |
| Dente de serra | 245.049 | 235.623 | 4 % |
| Aleatória | 714.083 | 715.817 | **−0,2 %** |

Na lista aleatória o galope custa um pouco mais: é o preço do seguro, pago para
ganhar muito nos dados com estrutura. O `listsort.txt` descreve essa troca na seção
"Galloping".

Em "poucos valores distintos" também ajuda a regra nova de runs decrescentes com
empate (3.13), porque trechos de valores iguais não quebram mais o run.

## Como o porte foi feito

- `goto` virou uma função interna que devolve `"S"` (terminou), `"A"` ou `"B"` (copiar
  o resto de um lado); a parte final do C, depois dos rótulos, fica fora dela;
- ponteiros viraram índices; `memcpy`/`memmove` viraram atribuição de fatias;
- `key=` virou o par (chave, item), comparando só a chave (o C usa dois vetores paralelos);
- as funções `minrun` vêm de `ordenacao/minrun.py`; `list_sort(..., minrun="pochmann")`
  imita o CPython 3.15, conferido contra o interpretador de verdade.
