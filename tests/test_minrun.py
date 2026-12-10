from ordenacao.minrun import MAX_MINRUN, fatias, minrun_classico, minruns_classico, minruns_pochmann


def test_minrun_classico_valores_conhecidos():
    assert minrun_classico(63) == 63
    assert minrun_classico(64) == 32
    assert minrun_classico(65) == 33
    assert minrun_classico(2112) == 33  # exemplo do listsort.txt


def test_exemplo_315_do_listsort():
    assert fatias(315, minruns_classico) == [40, 40, 40, 40, 40, 40, 40, 35]
    assert fatias(315, minruns_pochmann) == [39, 39, 40, 39, 39, 40, 39, 40]


def test_exemplo_32769_do_listsort():
    antigo = fatias(32769, minruns_classico)
    novo = fatias(32769, minruns_pochmann)
    assert len(antigo) == 993
    assert len(novo) == 1024
    assert set(novo[:-1]) == {32} and novo[-1] == 33


def test_promessas_da_regra_nova_ate_20000():
    # As quatro garantias do listsort.txt, em todos os níveis da árvore de merges.
    for n in range(1, 20001):
        tam = fatias(n)
        assert sum(tam) == n
        pequeno, grande = MAX_MINRUN // 2, MAX_MINRUN
        while len(tam) > 1:
            assert len(tam).bit_count() == 1  # número de runs é potência de 2
            assert min(tam) >= min(n, pequeno) and max(tam) <= grande
            assert max(tam) - min(tam) <= 1  # no máximo dois tamanhos, vizinhos
            pares = list(zip(tam[::2], tam[1::2]))
            assert all(abs(a - b) <= 1 for a, b in pares)  # merges equilibrados
            tam = [a + b for a, b in pares]
            pequeno, grande = pequeno * 2, grande * 2
        assert tam == [n]
