from experimentos.altura_pilha import exemplos
from experimentos.busca_pilha_2002 import M, S, pilha_2002, pilha_apos_colapsos
from ordenacao import politicas as P


def test_construcao_de_gouw_no_modelo_de_comprimentos():
    etapas = list(exemplos())
    assert len(etapas) == 4
    esperada = []
    for entrada, par in zip(etapas, [(36, 32), (106, 69), (249, 142), (537, 287)]):
        esperada = [*par, *esperada]
        assert min(entrada) >= M
        assert pilha_2002(entrada) == esperada
        corrigida = pilha_apos_colapsos(entrada, P._colapso_2015)
        assert sum(corrigida) == sum(entrada)
        assert P.violacao_do_invariante(corrigida) is None
        assert S[len(corrigida)] <= sum(entrada)


def test_altura_apos_colapso_difere_do_pico_ao_empilhar():
    entrada = list(exemplos())[2]
    assert S[5] == 398 < sum(entrada) == 634 < S[6] == 666
    assert P.timsort_2002(entrada).altura_maxima == P.timsort_2015(entrada).altura_maxima == 6
    assert len(pilha_2002(entrada)) == 6
    assert pilha_apos_colapsos(entrada, P._colapso_2015) == [602, 32]
