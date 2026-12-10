"""minrun: o tamanho mínimo de cada run antes de começar os merges.

Em dados aleatórios os runs naturais são curtíssimos (em média 2). Por isso o
Timsort estica cada run até `minrun` elementos com uma inserção binária, que é
rápida em listas pequenas. A escolha de `minrun` decide se a árvore de merges
fica equilibrada.

- ``minrun_classico(n)``: a regra do CPython até a 3.14 (`merge_compute_minrun`):
  pega os 6 bits mais altos de n e soma 1 se algum bit descartado for 1.
  Resultado entre 32 e 64, igual para todos os runs.
- ``minruns_pochmann(n)``: a regra de Stefan Pochmann (2025), no `main` do CPython
  (ainda não está na 3.14.0): cada run recebe floor ou ceil de n / 2**e, de modo
  que o número de runs é potência de 2 e os pares juntados diferem no máximo em 1.
"""

from __future__ import annotations

from itertools import count
from typing import Iterator

MAX_MINRUN = 64  # igual ao do CPython


def minrun_classico(n: int) -> int:
    r = 0  # vira 1 se algum bit 1 for descartado
    while n >= MAX_MINRUN:
        r |= n & 1
        n >>= 1
    return n + r


def minruns_classico(n: int) -> Iterator[int]:
    """O mesmo minrun para sempre (para ter a mesma interface do gerador novo)."""
    m = minrun_classico(n)
    for _ in count():
        yield m


def minruns_pochmann(n: int) -> Iterator[int]:
    """Gerador de minruns da versão nova. Só inteiros: soma n e divide por 2**e."""
    e = 0
    while (n >> e) >= MAX_MINRUN:
        e += 1
    mascara = (1 << e) - 1
    atual = 0
    while True:
        atual += n
        yield atual >> e
        atual &= mascara


def fatias(n: int, gerador=minruns_pochmann) -> list[int]:
    """Tamanhos dos runs que sairiam numa lista aleatória de n elementos.

    (Em dados aleatórios quase todo run natural é menor que minrun, então cada
    run fica exatamente com o tamanho pedido; o último fica com o que sobrar.)
    """
    tamanhos, total = [], 0
    for m in gerador(n):
        if total >= n:
            break
        m = min(m, n - total)
        tamanhos.append(m)
        total += m
    return tamanhos
