# 4. minrun de 2025: equilíbrio perfeito sem sorte

Em dados aleatórios quase não há runs naturais (o tamanho médio é 2). O Timsort
então cria runs artificiais de tamanho `minrun`, com inserção binária. Se os runs
tiverem todos o mesmo tamanho e forem uma potência de 2 em número, todos os merges
ficam equilibrados, que é o melhor caso de um mergesort.

## A regra clássica (CPython até a 3.14)

```python
def minrun_classico(n):
    r = 0
    while n >= 64:
        r |= n & 1     # lembra se algum bit 1 foi descartado
        n >>= 1
    return n + r       # entre 32 e 64
```

Funciona bem quando n / minrun dá uma potência de 2, ou fica logo abaixo. Mas o próprio
`listsort.txt` mostra casos ruins:

| n | runs com a regra clássica | problema |
|---|---|---|
| 315 | `40 40 40 40 40 40 40 35` | o último é menor |
| 32.769 (2¹⁵ + 1) | 993 runs de 33 | 993 não é potência de 2 |

## A regra de Stefan Pochmann (2025, gh-135551)

A ideia: o tamanho ideal de cada run é n / 2^e (por exemplo 315 / 8 = 39,375). Não dá
para ter 39,375 elementos, então se usa o piso e se guarda a sobra para o próximo,
como quem distribui centavos:

```
39,375 → 39 (sobra 0,375)
0,375 + 39,375 = 39,75 → 39 (sobra 0,75)
0,75 + 39,375 = 40,125 → 40 (sobra 0,125)
...
```

Sem frações: soma-se n e divide-se por 2^e com deslocamento de bits.

```python
def minruns_pochmann(n):
    e = 0
    while (n >> e) >= 64:
        e += 1
    mascara = (1 << e) - 1
    atual = 0
    while True:
        atual += n
        yield atual >> e
        atual &= mascara
```

Resultado para 315: `39 39 40 39 39 40 39 40`, e a árvore fica

```
39 39 40 39 39 40 39 40
  78    79    79    79
     157         158
           315
```

## As quatro promessas, conferidas

O `listsort.txt` afirma que, em **todos** os níveis da árvore de merges:

1. o número de runs é potência de 2;
2. aparecem no máximo dois tamanhos;
3. quando aparecem dois, diferem em 1;
4. os pares juntados nunca diferem em mais de 1.

O teste `test_promessas_da_regra_nova_ate_20000` confere as quatro para todo n de 1 a
20.000 (o CPython conferiu até 2 milhões). O teste `test_exemplo_32769_do_listsort`
confere os 993 runs da regra antiga contra os 1.024 da nova.

## Em que versão está

Conferido nas tags: `minrun_next` **não** existe no `listobject.c` da `v3.14.0` e
**existe na `v3.15.0`** (entrou no `main` no commit `2fc68e1`, 27/06/2025). Comparando as
duas tags, todas as outras funções da ordenação são idênticas: entre a 3.14 e a 3.15 só
mudou o minrun. Por isso `ordenacao/cpython.py` cobre as duas, trocando só o gerador de
minrun (ver capítulo 5).
