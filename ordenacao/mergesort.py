"""Uma ordenação de verdade, em Python puro, montada com as peças do estudo.

Passo 1: percorre a lista achando runs naturais; run curto é esticado até
`minrun` com inserção binária estável (como o `binarysort` do CPython).
Passo 2: entrega os comprimentos para uma política de merge (`politicas.py`)
e faz cada merge que ela pedir.

Não tem galope (*galloping*) ainda: o merge é o simples, de dois ponteiros.
Por isso o número de comparações não bate exatamente com o `list.sort` do
CPython; a ideia aqui é comparar as *políticas* entre si na mesma base.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from . import politicas
from .minrun import minruns_classico, minruns_pochmann

GERADORES_MINRUN = {"classico": minruns_classico, "pochmann": minruns_pochmann}
POLITICAS_REAIS = (
    "timsort_2002", "timsort_2015", "powersort", "powersort_artigo", "peeksort",
    "adaptive_shiverssort", "alpha_merge",
)


@dataclass
class Estatisticas:
    comparacoes: int
    comparacoes_nos_runs: int
    comparacoes_nos_merges: int
    custo_merge: int
    runs: list[int]
    altura_maxima: int


def ordenar(
    lista: list,
    *,
    key: Callable | None = None,
    politica: str = "powersort",
    minrun: str = "classico",
) -> tuple[list, Estatisticas]:
    """Devolve (nova lista ordenada, estatísticas). Estável, como `sorted`."""
    if politica not in POLITICAS_REAIS:
        raise ValueError(f"política desconhecida: {politica}; use uma de {POLITICAS_REAIS}")
    if minrun not in GERADORES_MINRUN:
        raise ValueError(f"minrun desconhecido: {minrun}; use 'classico' ou 'pochmann'")

    if key is None:
        a = list(lista)
        chave = None
    else:
        # Decora com a chave, ordena pela chave e tira a decoração no fim.
        a = [(key(x), x) for x in lista]
        chave = 0

    contador = [0]

    def menor(x, y) -> bool:
        contador[0] += 1
        if chave is None:
            return x < y
        return x[0] < y[0]

    runs = _achar_runs_com_minrun(a, menor, GERADORES_MINRUN[minrun](len(a)))
    nos_runs = contador[0]

    def ao_juntar(inicio: int, ta: int, tb: int) -> None:
        _merge(a, inicio, inicio + ta, inicio + ta + tb, menor)

    if not runs:
        res = politicas.Resultado(politica)
    elif politica == "powersort_artigo":
        res = politicas.powersort(runs, final="artigo", ao_juntar=ao_juntar)
    else:
        res = politicas.POLITICAS[politica](runs, ao_juntar=ao_juntar)

    if chave is not None:
        a = [x for _, x in a]
    est = Estatisticas(
        comparacoes=contador[0],
        comparacoes_nos_runs=nos_runs,
        comparacoes_nos_merges=contador[0] - nos_runs,
        custo_merge=res.custo,
        runs=runs,
        altura_maxima=res.altura_maxima,
    )
    return a, est


def _achar_runs_com_minrun(a: list, menor, minruns) -> list[int]:
    n = len(a)
    comprimentos = []
    i = 0
    while i < n:
        # Run natural: crescente, ou estritamente decrescente (aí inverte).
        j = i + 1
        if j < n:
            if menor(a[j], a[i]):
                while j + 1 < n and menor(a[j + 1], a[j]):
                    j += 1
                a[i:j + 1] = a[i:j + 1][::-1]
            else:
                while j + 1 < n and not menor(a[j + 1], a[j]):
                    j += 1
        fim = j + 1 if j < n else n
        tamanho = fim - i
        m = next(minruns)
        if tamanho < m:
            alvo = min(i + m, n)
            _insercao_binaria(a, i, fim, alvo, menor)
            fim = alvo
        comprimentos.append(fim - i)
        i = fim
    return comprimentos


def _insercao_binaria(a: list, lo: int, ja_ordenado: int, hi: int, menor) -> None:
    """Ordena a[lo:hi] sabendo que a[lo:ja_ordenado] já está em ordem. Estável."""
    for k in range(ja_ordenado, hi):
        x = a[k]
        esq, dir_ = lo, k
        while esq < dir_:  # acha o 1º lugar em que x < a[meio]
            meio = (esq + dir_) // 2
            if menor(x, a[meio]):
                dir_ = meio
            else:
                esq = meio + 1
        a[esq + 1:k + 1] = a[esq:k]
        a[esq] = x


def _merge(a: list, lo: int, meio: int, hi: int, menor) -> None:
    """Junta a[lo:meio] e a[meio:hi], já ordenados. Em empate, fica o da esquerda."""
    esquerda = a[lo:meio]
    i, j, k = 0, meio, lo
    while i < len(esquerda) and j < hi:
        if menor(a[j], esquerda[i]):
            a[k] = a[j]
            j += 1
        else:
            a[k] = esquerda[i]
            i += 1
        k += 1
    while i < len(esquerda):
        a[k] = esquerda[i]
        i += 1
        k += 1
