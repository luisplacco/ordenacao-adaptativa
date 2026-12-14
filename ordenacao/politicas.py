"""Simulador de políticas de merge, olhando só para os comprimentos dos runs.

Toda ordenação por merge "natural" (que aproveita os runs que já existem) tem
duas partes: achar os runs e decidir em que ordem juntar runs vizinhos. Este
módulo isola a segunda parte. Cada política recebe a lista de comprimentos e
devolve quanto custou juntar tudo.

Custo de um merge = tamanho do resultado (len A + len B). É a medida usada por
Munro & Wild (2018) e por Auger, Jugé, Nicaud & Pivoteau (2018); ela acompanha
de perto o número de comparações e de cópias de uma ordenação de verdade.

Políticas:
- ``timsort_2002``: a regra original do Tim Peters (`merge_collapse` do CPython
  até o 2.7.9), que tem o bug achado por de Gouw et al. em 2015;
- ``timsort_2015``: a correção do CPython (issue 23515, fevereiro de 2015);
- ``powersort``: a política do CPython desde a 3.11 (Munro & Wild);
- ``powersort_k``: a política de várias vias de Cawley Gelling et al. (2023);
- ``peeksort``: a versão binária "de cima para baixo" de Munro & Wild;
- ``adaptive_shiverssort`` e ``alpha_merge``: políticas binárias da literatura;
- ``esquerda_para_direita`` e ``pares``: duas ideias ingênuas, para comparação;
- ``otimo``: a melhor ordem possível, por programação dinâmica (lenta, só para medir).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Callable, Sequence

from .runs import validar_comprimentos


@dataclass
class Run:
    inicio: int
    tamanho: int
    potencia: int = 0


@dataclass
class Violacao:
    """Momento em que a pilha do Timsort ficou fora do invariante prometido."""

    runs_lidos: int
    pilha: list[int]
    posicao: int  # índice i em que pilha[i] <= pilha[i+1] + pilha[i+2]


@dataclass
class Resultado:
    politica: str
    custo: int = 0
    merges: list[tuple[int, ...]] = field(default_factory=list)
    altura_maxima: int = 0
    violacoes: list[Violacao] = field(default_factory=list)
    # Opcional: chamado a cada merge com (inicio, tamanho_a, tamanho_b). É por aqui
    # que a ordenação de verdade (mergesort.py) junta os elementos.
    ao_juntar: Callable[[int, int, int], None] | None = field(default=None, repr=False)


def _juntar(pilha: list[Run], i: int, res: Resultado) -> None:
    """Junta pilha[i] com pilha[i+1] (como o `merge_at` do CPython)."""
    a, b = pilha[i], pilha[i + 1]
    if res.ao_juntar is not None:
        res.ao_juntar(a.inicio, a.tamanho, b.tamanho)
    res.custo += a.tamanho + b.tamanho
    res.merges.append((a.tamanho, b.tamanho))
    # O run resultante fica com o início e a potência do run da esquerda.
    pilha[i] = Run(a.inicio, a.tamanho + b.tamanho, a.potencia)
    del pilha[i + 1]


def _empilhar(pilha: list[Run], run: Run, res: Resultado) -> None:
    pilha.append(run)
    res.altura_maxima = max(res.altura_maxima, len(pilha))


def _colapso_final_cpython(pilha: list[Run], res: Resultado) -> None:
    """`merge_force_collapse`: no fim, junta tudo o que sobrou na pilha."""
    while len(pilha) > 1:
        n = len(pilha) - 2
        if n > 0 and pilha[n - 1].tamanho < pilha[n + 1].tamanho:
            n -= 1
        _juntar(pilha, n, res)


# ---------------------------------------------------------------- Timsort


def _colapso_2002(p: list[Run], res: Resultado) -> None:
    """`merge_collapse` original. Olha só os 3 runs do topo da pilha."""
    while len(p) > 1:
        n = len(p) - 2
        if n > 0 and p[n - 1].tamanho <= p[n].tamanho + p[n + 1].tamanho:
            if p[n - 1].tamanho < p[n + 1].tamanho:
                n -= 1
            _juntar(p, n, res)
        elif p[n].tamanho <= p[n + 1].tamanho:
            _juntar(p, n, res)
        else:
            break


def _colapso_2015(p: list[Run], res: Resultado) -> None:
    """`merge_collapse` corrigido: confere também o 4º run a partir do topo."""
    while len(p) > 1:
        n = len(p) - 2
        if (n > 0 and p[n - 1].tamanho <= p[n].tamanho + p[n + 1].tamanho) or (
            n > 1 and p[n - 2].tamanho <= p[n - 1].tamanho + p[n].tamanho
        ):
            if p[n - 1].tamanho < p[n + 1].tamanho:
                n -= 1
            _juntar(p, n, res)
        elif p[n].tamanho <= p[n + 1].tamanho:
            _juntar(p, n, res)
        else:
            break


def violacao_do_invariante(pilha: Sequence[int]) -> int | None:
    """Devolve o primeiro i com pilha[i] <= pilha[i+1] + pilha[i+2], ou None.

    O invariante que o Timsort promete (do fundo para o topo):
    cada run é maior que a soma dos dois acima dele, e maior que o de cima.
    É ele que garante que a pilha cresce no máximo como log na base phi de n.
    """
    for i in range(len(pilha) - 2):
        if pilha[i] <= pilha[i + 1] + pilha[i + 2]:
            return i
    for i in range(len(pilha) - 1):
        if pilha[i] <= pilha[i + 1]:
            return i
    return None


def _timsort(comprimentos: Sequence[int], colapso, nome: str, ao_juntar=None) -> Resultado:
    res = Resultado(nome, ao_juntar=ao_juntar)
    pilha: list[Run] = []
    inicio = 0
    for k, L in enumerate(validar_comprimentos(comprimentos), start=1):
        _empilhar(pilha, Run(inicio, L), res)
        inicio += L
        colapso(pilha, res)
        i = violacao_do_invariante([r.tamanho for r in pilha])
        if i is not None:
            res.violacoes.append(Violacao(k, [r.tamanho for r in pilha], i))
    _colapso_final_cpython(pilha, res)
    return res


def timsort_2002(comprimentos: Sequence[int], ao_juntar=None) -> Resultado:
    return _timsort(comprimentos, _colapso_2002, "timsort_2002", ao_juntar)


def timsort_2015(comprimentos: Sequence[int], ao_juntar=None) -> Resultado:
    return _timsort(comprimentos, _colapso_2015, "timsort_2015", ao_juntar)


# ---------------------------------------------------------------- Powersort


def powerloop(s1: int, n1: int, n2: int, n: int) -> int:
    """Potência da fronteira entre dois runs vizinhos (cópia do `powerloop` do CPython).

    O primeiro run começa em s1 e tem n1 elementos; o segundo vem logo depois e
    tem n2. A potência é a profundidade, numa árvore binária "ideal" sobre o
    intervalo [0, n), do nó que separa os pontos médios dos dois runs.
    O laço faz a divisão binária a/n e b/n um bit por vez, sem multiplicar.
    """
    assert s1 >= 0 and n1 > 0 and n2 > 0 and s1 + n1 + n2 <= n
    resultado = 0
    a = 2 * s1 + n1  # 2 * (ponto médio do 1º run)
    b = a + n1 + n2  # 2 * (ponto médio do 2º run)
    while True:
        resultado += 1
        if a >= n:  # os dois bits valem 1
            a -= n
            b -= n
        elif b >= n:  # bit de a = 0, bit de b = 1: achou a diferença
            break
        a <<= 1
        b <<= 1
    return resultado


def potencia_pela_definicao(s1: int, n1: int, n2: int, n: int) -> int:
    """Mesma potência, pela definição do listsort.txt, com frações exatas.

    É o menor L tal que o intervalo ((s1 + n1/2)/n, (s2 + n2/2)/n] contém um
    número da forma J / 2**L. Serve para testar o `powerloop`.
    """
    a = Fraction(2 * s1 + n1, 2 * n)
    b = Fraction(2 * (s1 + n1) + n2, 2 * n)
    L = 0
    while True:
        L += 1
        J = (b * 2**L).numerator // (b * 2**L).denominator  # floor(b * 2^L)
        if Fraction(J, 2**L) > a:
            return L


def powersort(comprimentos: Sequence[int], final: str = "cpython", ao_juntar=None) -> Resultado:
    """Powersort. `final="cpython"` usa o colapso final do CPython;
    `final="artigo"` junta sempre os dois do topo, como no Algoritmo 2 de Munro & Wild."""
    comprimentos = validar_comprimentos(comprimentos)
    n = sum(comprimentos)
    res = Resultado("powersort" if final == "cpython" else "powersort_artigo", ao_juntar=ao_juntar)
    pilha: list[Run] = []
    inicio = 0
    for L in comprimentos:
        if pilha:
            topo = pilha[-1]
            p = powerloop(topo.inicio, topo.tamanho, L, n)
            while len(pilha) > 1 and pilha[-2].potencia > p:
                _juntar(pilha, len(pilha) - 2, res)
            pilha[-1].potencia = p
        _empilhar(pilha, Run(inicio, L), res)
        inicio += L
    if final == "cpython":
        _colapso_final_cpython(pilha, res)
    else:
        while len(pilha) > 1:
            _juntar(pilha, len(pilha) - 2, res)
    return res


def _potencia_k(inicio: int, esquerda: int, direita: int, n: int, k: int) -> int:
    """Posição do primeiro dígito diferente dos centros normalizados em base k."""
    denominador = 2 * n
    a = 2 * inicio + esquerda
    b = a + esquerda + direita
    potencia = 1
    while True:
        digito_a, a = divmod(a * k, denominador)
        digito_b, b = divmod(b * k, denominador)
        if digito_a != digito_b:
            return potencia
        potencia += 1


def _juntar_grupo(pilha: list[Run], res: Resultado) -> None:
    """Junta o run corrente com o grupo à esquerda separado pela mesma potência."""
    potencia = pilha[-2].potencia
    primeiro = len(pilha) - 2
    while primeiro > 0 and pilha[primeiro - 1].potencia == potencia:
        primeiro -= 1
    comprimentos = tuple(run.tamanho for run in pilha[primeiro:])
    tamanho = sum(comprimentos)
    res.merges.append(comprimentos)
    res.custo += tamanho
    pilha[primeiro:] = [Run(pilha[primeiro].inicio, tamanho)]


def powersort_k(comprimentos: Sequence[int], k: int) -> Resultado:
    """Simula a árvore do Multiway Powersort com até k runs por merge."""
    if not isinstance(k, int) or k < 2:
        raise ValueError("k precisa ser um inteiro maior ou igual a 2")
    comprimentos = validar_comprimentos(comprimentos)
    n = sum(comprimentos)
    res = Resultado(f"powersort_{k}_vias")
    pilha: list[Run] = []
    inicio = 0
    for tamanho in comprimentos:
        if pilha:
            corrente = pilha[-1]
            potencia = _potencia_k(corrente.inicio, corrente.tamanho, tamanho, n, k)
            while len(pilha) > 1 and pilha[-2].potencia > potencia:
                _juntar_grupo(pilha, res)
            pilha[-1].potencia = potencia
        _empilhar(pilha, Run(inicio, tamanho), res)
        inicio += tamanho
    while len(pilha) > 1:
        _juntar_grupo(pilha, res)
    return res


def peeksort(comprimentos: Sequence[int], ao_juntar=None) -> Resultado:
    """Peeksort (Munro & Wild 2018, Algoritmo 1): recursivo, de cima para baixo.

    Em cada trecho, corta na fronteira entre runs mais próxima do meio, resolve as
    duas metades e junta. Aqui as fronteiras são conhecidas de antemão (só temos os
    comprimentos), então e = fim do primeiro run e s = início do último, exatos.
    Posições começam em 1, como no artigo.
    """
    comprimentos = validar_comprimentos(comprimentos)
    res = Resultado("peeksort", ao_juntar=ao_juntar)
    inicios, fins, pos = [], [], 1
    for L in comprimentos:
        inicios.append(pos)
        fins.append(pos + L - 1)
        pos += L

    from bisect import bisect_right

    def run_de(p: int) -> int:
        return bisect_right(inicios, p) - 1

    def juntar(l: int, meio: int, r: int) -> None:
        # A[l..meio] com A[meio+1..r]
        if res.ao_juntar is not None:
            res.ao_juntar(l - 1, meio - l + 1, r - meio)
        res.custo += r - l + 1
        res.merges.append((meio - l + 1, r - meio))

    def rec(l: int, r: int, profundidade: int) -> None:
        res.altura_maxima = max(res.altura_maxima, profundidade)
        e = min(fins[run_de(l)], r)
        s = max(inicios[run_de(r)], l)
        if e == r or s == l:
            return
        m = l + (r - l) // 2
        if m <= e:
            rec(e + 1, r, profundidade + 1)
            juntar(l, e, r)
        elif m >= s:
            rec(l, s - 1, profundidade + 1)
            juntar(l, s - 1, r)
        else:
            k = run_de(m)
            i, j = inicios[k], fins[k]
            if m - i < j - m:
                rec(l, i - 1, profundidade + 1)
                rec(i, r, profundidade + 1)
                juntar(l, i - 1, r)
            else:
                rec(l, j, profundidade + 1)
                rec(j + 1, r, profundidade + 1)
                juntar(l, j, r)

    if comprimentos:
        rec(1, pos - 1, 1)
    return res


# ---------------------------------------------------------------- outras políticas binárias


def adaptive_shiverssort(comprimentos: Sequence[int], ao_juntar=None) -> Resultado:
    """Adaptive ShiversSort (Jugé, Algoritmo 1 com c = 1)."""
    res = Resultado("adaptive_shiverssort", ao_juntar=ao_juntar)
    pilha: list[Run] = []
    inicio = 0
    for tamanho in validar_comprimentos(comprimentos):
        _empilhar(pilha, Run(inicio, tamanho), res)
        inicio += tamanho
        while len(pilha) >= 3:
            x, y, z = pilha[-3:]
            # bit_length() - 1 é a parte inteira de log₂ para inteiros positivos.
            if x.tamanho.bit_length() > max(y.tamanho, z.tamanho).bit_length():
                break
            _juntar(pilha, len(pilha) - 3, res)
    while len(pilha) > 1:
        _juntar(pilha, len(pilha) - 2, res)
    return res


def alpha_merge(comprimentos: Sequence[int], ao_juntar=None) -> Resultado:
    """α-merge (Buss & Knop, Algoritmo 6), com a razão exata α = 7/4."""
    res = Resultado("alpha_merge", ao_juntar=ao_juntar)
    pilha: list[Run] = []
    inicio = 0
    for tamanho in validar_comprimentos(comprimentos):
        _empilhar(pilha, Run(inicio, tamanho), res)
        inicio += tamanho
        while len(pilha) >= 2:
            y, z = pilha[-2].tamanho, pilha[-1].tamanho
            x = pilha[-3].tamanho if len(pilha) >= 3 else None
            if 4 * y >= 7 * z and (x is None or 4 * x >= 7 * y):
                break
            indice = len(pilha) - 2
            if x is not None and x < z:
                indice -= 1
            _juntar(pilha, indice, res)
    while len(pilha) > 1:
        _juntar(pilha, len(pilha) - 2, res)
    return res


# ---------------------------------------------------------------- comparação


def esquerda_para_direita(comprimentos: Sequence[int]) -> Resultado:
    """Junta o acumulado com o próximo run. Simples e, no pior caso, quadrático."""
    res = Resultado("esquerda_para_direita")
    comprimentos = validar_comprimentos(comprimentos)
    acumulado = comprimentos[0] if comprimentos else 0
    for L in comprimentos[1:]:
        res.custo += acumulado + L
        res.merges.append((acumulado, L))
        acumulado += L
    res.altura_maxima = min(len(comprimentos), 2)
    return res


def pares(comprimentos: Sequence[int]) -> Resultado:
    """Mergesort natural clássico: junta (1,2), (3,4)... e repete a rodada."""
    res = Resultado("pares")
    nivel = validar_comprimentos(comprimentos)
    res.altura_maxima = len(nivel)
    while len(nivel) > 1:
        proximo = []
        for i in range(0, len(nivel) - 1, 2):
            res.custo += nivel[i] + nivel[i + 1]
            res.merges.append((nivel[i], nivel[i + 1]))
            proximo.append(nivel[i] + nivel[i + 1])
        if len(nivel) % 2:
            proximo.append(nivel[-1])
        nivel = proximo
    return res


def otimo(comprimentos: Sequence[int]) -> Resultado:
    """Custo mínimo possível juntando só runs vizinhos (árvore alfabética ótima).

    Programação dinâmica com a otimização de Knuth (1971): O(r^2) em vez de O(r^3).
    Só devolve o custo; serve de régua para as outras políticas.
    """
    L = validar_comprimentos(comprimentos)
    r = len(L)
    res = Resultado("otimo")
    if r <= 1:
        return res
    soma = [0]
    for x in L:
        soma.append(soma[-1] + x)
    custo = [[0] * r for _ in range(r)]
    corte = [[0] * r for _ in range(r)]
    for i in range(r):
        corte[i][i] = i
    for tam in range(2, r + 1):
        for i in range(0, r - tam + 1):
            j = i + tam - 1
            melhor, melhor_k = None, i
            lo = corte[i][j - 1]
            hi = corte[i + 1][j] if i + 1 <= j else j - 1
            for k in range(lo, min(hi, j - 1) + 1):
                c = custo[i][k] + custo[k + 1][j]
                if melhor is None or c < melhor:
                    melhor, melhor_k = c, k
            custo[i][j] = melhor + soma[j + 1] - soma[i]
            corte[i][j] = melhor_k
    res.custo = custo[0][r - 1]
    return res


def otimo_cubico(comprimentos: Sequence[int]) -> int:
    """A mesma conta sem a otimização de Knuth, O(r^3). Só para testar `otimo`."""
    L = validar_comprimentos(comprimentos)
    r = len(L)
    soma = [0]
    for x in L:
        soma.append(soma[-1] + x)
    custo = [[0] * r for _ in range(r)]
    for tam in range(2, r + 1):
        for i in range(0, r - tam + 1):
            j = i + tam - 1
            custo[i][j] = min(custo[i][k] + custo[k + 1][j] for k in range(i, j)) + soma[j + 1] - soma[i]
    return custo[0][r - 1] if r else 0


POLITICAS: dict[str, Callable[[Sequence[int]], Resultado]] = {
    "timsort_2002": timsort_2002,
    "timsort_2015": timsort_2015,
    "powersort": powersort,
    "peeksort": peeksort,
    "adaptive_shiverssort": adaptive_shiverssort,
    "alpha_merge": alpha_merge,
    "esquerda_para_direita": esquerda_para_direita,
    "pares": pares,
}
