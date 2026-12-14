from itertools import accumulate, product
from math import log2
from random import Random

import pytest

from ordenacao.politicas import adaptive_shiverssort, alpha_merge, powersort, powersort_k
from ordenacao.runs import limite_inferior


def _arvore_k(comprimentos, k):
    """Algoritmo 1 de Multiway Powersort: divide nas fronteiras de menor potência."""
    fins = list(accumulate(comprimentos))
    n = fins[-1]
    centros = [2 * fim - tamanho for fim, tamanho in zip(fins, comprimentos)]
    potencias = []
    for esq, dir_ in zip(centros, centros[1:]):
        potencia = 1
        while esq * k**potencia // (2 * n) == dir_ * k**potencia // (2 * n):
            potencia += 1
        potencias.append(potencia)

    def visitar(inicio, fim):
        if fim - inicio == 1:
            return
        menor = min(potencias[inicio:fim - 1])
        cortes = [inicio]
        cortes.extend(i + 1 for i in range(inicio, fim - 1) if potencias[i] == menor)
        cortes.append(fim)
        filhos = list(zip(cortes, cortes[1:]))
        for a, b in filhos:
            visitar(a, b)
        merges.append(tuple(sum(comprimentos[a:b]) for a, b in filhos))

    merges = []
    visitar(0, len(comprimentos))
    return merges


@pytest.mark.parametrize("k", [2, 3, 4, 8])
def test_powersort_k_reproduz_arvore_das_potencias(k):
    for quantidade in range(1, 7):
        for comp in product(range(1, 4), repeat=quantidade):
            res = powersort_k(comp, k)
            assert res.merges == _arvore_k(comp, k)
            assert all(2 <= len(merge) <= k for merge in res.merges)
            assert sum(len(merge) - 1 for merge in res.merges) == quantidade - 1
            assert res.custo == sum(sum(merge) for merge in res.merges)
            if k == 2:
                assert res.merges == powersort(comp, final="artigo").merges


@pytest.mark.parametrize("k", [2, 3, 4, 8])
def test_powersort_k_respeita_limites_de_custo(k):
    rnd = Random(2026)
    for _ in range(150):
        comp = [rnd.choice([1, 2, 40, 211, 10000]) for _ in range(rnd.randint(2, 80))]
        limite = limite_inferior(comp) / log2(k)
        custo = powersort_k(comp, k).custo
        assert limite - 1e-9 <= custo <= limite + 2 * sum(comp) + 1e-9


def test_powersort_k_casos_simples_e_validacao():
    assert powersort_k([], 4).custo == 0
    assert powersort_k([10], 4).merges == []
    assert powersort_k([1, 1, 1, 1], 4).merges == [(1, 1, 1, 1)]
    # Potências [1, 2] precisam de dois merges separados no colapso final.
    assert powersort_k([3, 1, 1], 3).merges == [(1, 1), (3, 2)]
    for k in (0, 1, 2.5):
        with pytest.raises(ValueError):
            powersort_k([1, 2], k)
    with pytest.raises(ValueError):
        powersort_k([1, 0], 4)


def _shivers_por_estado(comprimentos):
    """Regra de sucessão da Proposição 18 de Jugé, sem simular a pilha."""
    estado = list(comprimentos)
    merges = []
    while len(estado) >= 2:
        niveis = [tamanho.bit_length() - 1 for tamanho in estado]
        for i in range(len(estado) - 2):
            if niveis[i] <= max(niveis[i + 1:i + 3]):
                break
        else:
            i = len(estado) - 2
        merge = tuple(estado[i:i + 2])
        estado[i:i + 2] = [sum(merge)]
        merges.append(merge)
    return merges


def test_adaptive_shiverssort_bate_com_a_regra_por_estado_e_com_o_limite():
    for quantidade in range(7):
        for comp in product([1, 2, 3, 4], repeat=quantidade):
            res = adaptive_shiverssort(comp)
            assert res.merges == _shivers_por_estado(comp)
            assert res.custo <= limite_inferior(comp) + (24 / 5 - log2(5)) * sum(comp) + 1e-9


@pytest.mark.parametrize(
    ("comp", "merges"),
    [
        ([], []),
        ([42], []),
        ([7, 4, 4], [(4, 4), (7, 8)]),  # Y = αZ não dispara um merge.
        ([7, 4, 8], [(7, 4), (11, 8)]),  # X < Z dá prioridade a X e Y.
        ([7, 4, 7], [(4, 7), (7, 11)]),  # X = Z dá prioridade a Y e Z.
    ],
)
def test_alpha_merge_escolhe_os_runs_certos(comp, merges):
    assert alpha_merge(comp).merges == merges
