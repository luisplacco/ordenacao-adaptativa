import random

import pytest

from ordenacao import politicas as P
from ordenacao.runs import limite_inferior


def sequencias(seed=1, quantas=300):
    rnd = random.Random(seed)
    for _ in range(quantas):
        r = rnd.randint(1, 60)
        estilo = rnd.choice(["uniforme", "exponencial", "dente"])
        if estilo == "uniforme":
            yield [rnd.randint(1, 100) for _ in range(r)]
        elif estilo == "exponencial":
            yield [max(1, int(rnd.expovariate(1 / 50))) for _ in range(r)]
        else:
            yield [rnd.choice([1, 2, 3, 500]) for _ in range(r)]


def test_exemplo_de_gouw_2015_quebra_o_invariante():
    # Exemplo do artigo de de Gouw et al. (CAV 2015).
    res = P.timsort_2002([120, 80, 25, 20, 30])
    assert res.merges[0] == (25, 20)
    assert res.violacoes, "a regra original deveria deixar a pilha fora do invariante"
    v = res.violacoes[0]
    assert v.pilha == [120, 80, 45, 30]
    assert v.posicao == 0  # 120 <= 80 + 45


def test_correcao_2015_mantem_o_invariante():
    for comp in sequencias():
        assert P.timsort_2015(comp).violacoes == []
    assert P.timsort_2015([120, 80, 25, 20, 30]).violacoes == []


@pytest.mark.parametrize("nome", list(P.POLITICAS) + ["otimo"])
def test_custo_nunca_abaixo_de_nH(nome):
    f = P.otimo if nome == "otimo" else P.POLITICAS[nome]
    for comp in sequencias():
        assert f(comp).custo >= limite_inferior(comp) - 1e-9


def test_otimo_eh_o_menor_de_todos():
    for comp in sequencias(seed=2, quantas=150):
        o = P.otimo(comp).custo
        for f in P.POLITICAS.values():
            assert o <= f(comp).custo


def test_otimizacao_de_knuth_bate_com_a_versao_cubica():
    for comp in sequencias(seed=3, quantas=200):
        comp = comp[:25]
        assert P.otimo(comp).custo == P.otimo_cubico(comp)


def test_teorema_6_munro_wild_powersort_custo_ate_nH_mais_2n():
    # Teorema 6 de Munro & Wild (ESA 2018), com o colapso final do artigo.
    for comp in sequencias(seed=4):
        n = sum(comp)
        assert P.powersort(comp, final="artigo").custo <= limite_inferior(comp) + 2 * n + 1e-9


def test_teorema_2_munro_wild_peeksort():
    # Teorema 2: custo <= n*H + 2n - (r + 2).
    # Achado: com um único run de tamanho 1 o limite dá -1 (e o custo é 0), então o
    # enunciado só vale de n >= 2 para cima. Aqui o caso n = 1 fica de fora.
    for comp in sequencias(seed=8):
        n, r = sum(comp), len(comp)
        if n < 2:
            continue
        assert P.peeksort(comp).custo <= limite_inferior(comp) + 2 * n - (r + 2) + 1e-9


def test_peeksort_corta_perto_do_meio():
    # Dois runs iguais: um merge só, do tamanho da lista.
    assert P.peeksort([50, 50]).merges == [(50, 50)]
    # Fronteiras em 10, 50 e 90 (de 100): o 1º corte é o do meio (50).
    assert P.peeksort([10, 40, 40, 10]).merges[-1] == (50, 50)


def test_powerloop_bate_com_a_definicao():
    rnd = random.Random(5)
    for _ in range(3000):
        n1, n2 = rnd.randint(1, 50), rnd.randint(1, 50)
        s1 = rnd.randint(0, 100)
        n = s1 + n1 + n2 + rnd.randint(0, 100)
        assert P.powerloop(s1, n1, n2, n) == P.potencia_pela_definicao(s1, n1, n2, n)


def test_powersort_mantem_potencias_decrescentes_na_pilha():
    # Invariante do listsort.txt: potências estritamente decrescentes do topo ao fundo
    # (lida do fundo para o topo, a lista de potências é crescente).
    for comp in sequencias(seed=6, quantas=100):
        n = sum(comp)
        inicio, pilha = 0, []
        for L in comp:
            if pilha:
                s, t, _ = pilha[-1]
                p = P.powerloop(s, t, L, n)
                while len(pilha) > 1 and pilha[-2][2] > p:
                    s2, t2, p2 = pilha[-2]
                    pilha[-2:] = [(s2, t2 + pilha[-1][1], p2)]
                pilha[-1] = (pilha[-1][0], pilha[-1][1], p)
                pots = [x[2] for x in pilha]
                assert all(a < b for a, b in zip(pots, pots[1:]))
            pilha.append((inicio, L, 0))
            inicio += L


def test_todas_juntam_tudo():
    for comp in sequencias(seed=7, quantas=100):
        for f in P.POLITICAS.values():
            res = f(comp)
            if len(comp) > 1:
                assert sum(res.merges[-1]) == sum(comp)
            assert len(res.merges) == len(comp) - 1
