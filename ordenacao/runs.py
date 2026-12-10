"""Runs naturais e a entropia das suas medidas.

Um *run* é um trecho que já vem em ordem: crescente (a0 <= a1 <= ...) ou
estritamente decrescente (a0 > a1 > ...). O run decrescente é invertido no
lugar; ser *estritamente* decrescente garante que a inversão não troca a ordem
de elementos iguais (estabilidade). É a regra que o CPython usou até a 3.12
(na 3.13 o "decrescente" ficou não estrito; ver docs/01-decifrando-o-listsort.md).

A entropia H dos comprimentos dos runs mede "quanta desordem" sobrou:
H = soma de (L_i / n) * log2(n / L_i). Uma lista já ordenada tem H = 0; uma
lista quebrada em r runs iguais tem H = log2(r).
"""

from __future__ import annotations

from math import log2
from typing import Iterable, Sequence


def achar_runs(a: list, menor=None) -> list[int]:
    """Divide a lista em runs naturais, inverte os decrescentes e devolve os comprimentos.

    A lista `a` é alterada no lugar (os runs decrescentes ficam invertidos).
    `menor(x, y)` decide se x < y; por padrão usa o operador `<`.
    """
    if menor is None:
        menor = _menor_padrao
    n = len(a)
    comprimentos = []
    i = 0
    while i < n:
        j = i + 1
        if j == n:
            comprimentos.append(1)
            break
        if menor(a[j], a[i]):  # estritamente decrescente
            while j + 1 < n and menor(a[j + 1], a[j]):
                j += 1
            a[i:j + 1] = a[i:j + 1][::-1]
        else:  # crescente (não decrescente)
            while j + 1 < n and not menor(a[j + 1], a[j]):
                j += 1
        comprimentos.append(j + 1 - i)
        i = j + 1
    return comprimentos


def entropia(comprimentos: Sequence[int]) -> float:
    """Entropia binária (em bits) da distribuição dos comprimentos dos runs."""
    n = sum(comprimentos)
    if n == 0:
        return 0.0
    return sum((L / n) * log2(n / L) for L in comprimentos if L > 0)


def limite_inferior(comprimentos: Sequence[int]) -> float:
    """n * H: nenhuma ordem de merges de runs vizinhos custa menos que isso.

    Vem da desigualdade de Kraft: numa árvore binária, as profundidades d_i das
    folhas obedecem soma(2^-d_i) <= 1, e daí soma(p_i * d_i) >= H.
    """
    return sum(comprimentos) * entropia(comprimentos)


def _menor_padrao(x, y) -> bool:
    return x < y


def validar_comprimentos(comprimentos: Iterable[int]) -> list[int]:
    lista = list(comprimentos)
    if any((not isinstance(L, int)) or L <= 0 for L in lista):
        raise ValueError("cada run precisa ter comprimento inteiro positivo")
    return lista
