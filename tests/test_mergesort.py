import random

import pytest

from ordenacao.mergesort import POLITICAS_REAIS, ordenar


def entradas(seed=11):
    rnd = random.Random(seed)
    yield []
    yield [1]
    yield list(range(1000))
    yield list(range(1000, 0, -1))
    yield [rnd.random() for _ in range(2000)]
    yield [rnd.randint(0, 5) for _ in range(1500)]  # muitos empates
    serra = []
    for _ in range(40):
        serra += sorted(rnd.random() for _ in range(rnd.randint(1, 300)))
    yield serra
    quase = list(range(3000))
    for _ in range(30):
        i, j = rnd.randrange(3000), rnd.randrange(3000)
        quase[i], quase[j] = quase[j], quase[i]
    yield quase


@pytest.mark.parametrize("politica", POLITICAS_REAIS)
@pytest.mark.parametrize("minrun", ["classico", "pochmann"])
def test_ordena_igual_ao_sorted(politica, minrun):
    for dados in entradas():
        saida, _ = ordenar(dados, politica=politica, minrun=minrun)
        assert saida == sorted(dados)


@pytest.mark.parametrize("politica", POLITICAS_REAIS)
def test_eh_estavel(politica):
    rnd = random.Random(12)
    dados = [(rnd.randint(0, 9), i) for i in range(5000)]
    saida, _ = ordenar(dados, key=lambda t: t[0], politica=politica)
    # sorted() é estável; se as duas listas são iguais, a nossa também é.
    assert saida == sorted(dados, key=lambda t: t[0])


def test_lista_ordenada_custa_n_menos_1_comparacoes():
    _, est = ordenar(list(range(10_000)))
    assert est.comparacoes == 9_999
    assert est.custo_merge == 0
