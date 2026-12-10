"""Porte fiel do `list.sort()` do CPython 3.13, 3.14 e 3.15 para Python puro.

Derivado de `Objects/listobject.c` do CPython, © Python Software Foundation, PSF License 2.0.
Lido na tag `v3.14.0`; as funções usadas aqui são iguais na 3.13 e na 3.15, que só troca
o minrun (use `minrun="pochmann"`). Cada função tem o nome da original em C. A meta é uma só: fazer
**exatamente as mesmas comparações, na mesma ordem**, que o `list.sort` do
interpretador. O teste `tests/test_cpython.py` confere isso contando as chamadas a
`__lt__` dos dois lados.

Diferenças em relação ao C, todas sem efeito nas comparações:
- o C usa ponteiros e `goto`; aqui são índices e funções que devolvem "S" (fim
  normal, *Succeed*), "A" ou "B" (copiar o resto de um dos lados, *CopyA/CopyB*);
- o C guarda chaves e valores em dois vetores; aqui, com `key=`, cada item vira
  o par (chave, item) e só a chave é comparada;
- não há tratamento de erro (no C, uma comparação que lança exceção aborta tudo).
"""

from __future__ import annotations

from typing import Callable

from .minrun import minruns_classico, minruns_pochmann
from .politicas import powerloop

MIN_GALLOP = 7


class _Estado:
    """O `MergeState` do C: a lista, a comparação, o min_gallop e a pilha de runs."""

    def __init__(self, a: list, lt: Callable, n: int):
        self.a = a
        self.lt = lt
        self.min_gallop = MIN_GALLOP
        self.listlen = n
        self.pending: list[list[int]] = []  # cada item: [base, len, power]


# ------------------------------------------------------------------ runs


def count_run(lt, a: list, lo: int, nremaining: int) -> int:
    """Tamanho do run que começa em `lo`. Run decrescente é invertido no lugar.

    Versão da 3.13+ (GH-116554): o "decrescente" aceita empates; trechos iguais são
    invertidos durante a leitura, e a inversão final do run devolve a ordem deles.
    """
    n = 1
    while n < nremaining:  # tenta crescente primeiro
        if lt(a[lo + n], a[lo + n - 1]):
            break
        n += 1
    if n == nremaining:
        return n
    # a[lo+n] é estritamente menor que o anterior.
    if n > 1:
        if lt(a[lo], a[lo + n - 1]):
            return n  # subiu em algum ponto: o run crescente acabou
        _inverter(a, lo, n)  # o prefixo era todo de iguais: vira decrescente
    n += 1
    neq = 0
    while n < nremaining:
        if lt(a[lo + n], a[lo + n - 1]):
            if neq:  # REVERSE_LAST_NEQ
                neq += 1
                _inverter(a, lo + n - neq, neq)
                neq = 0
        else:
            if lt(a[lo + n - 1], a[lo + n]):
                break  # o decrescente acabou
            neq += 1  # nem x < y nem y < x: são iguais
        n += 1
    if neq:
        neq += 1
        _inverter(a, lo + n - neq, neq)
    _inverter(a, lo, n)
    while n < nremaining:  # depois de inverter, talvez continue subindo
        if lt(a[lo + n], a[lo + n - 1]):
            break
        n += 1
    return n


def _inverter(a: list, inicio: int, tamanho: int) -> None:
    a[inicio:inicio + tamanho] = a[inicio:inicio + tamanho][::-1]


def binarysort(lt, a: list, lo: int, n: int, ok: int) -> None:
    """Inserção binária em a[lo:lo+n], sabendo que a[lo:lo+ok] já está em ordem."""
    if not ok:
        ok = 1
    for ok in range(ok, n):
        pivot = a[lo + ok]
        L, R = 0, ok
        while True:
            M = (L + R) >> 1
            if lt(pivot, a[lo + M]):
                R = M
            else:
                L = M + 1
            if not L < R:
                break
        a[lo + L + 1:lo + ok + 1] = a[lo + L:lo + ok]
        a[lo + L] = pivot


# ------------------------------------------------------------------ galope


def gallop_left(lt, key, a: list, base: int, n: int, hint: int) -> int:
    """Posição k em a[base:base+n] tal que a[..k) < key <= a[k..). Busca exponencial a partir de hint."""
    p = base + hint
    lastofs, ofs = 0, 1
    if lt(a[p], key):
        maxofs = n - hint
        while ofs < maxofs:
            if lt(a[p + ofs], key):
                lastofs = ofs
                ofs = (ofs << 1) + 1
            else:
                break
        if ofs > maxofs:
            ofs = maxofs
        lastofs += hint
        ofs += hint
    else:
        maxofs = hint + 1
        while ofs < maxofs:
            if lt(a[p - ofs], key):
                break
            lastofs = ofs
            ofs = (ofs << 1) + 1
        if ofs > maxofs:
            ofs = maxofs
        lastofs, ofs = hint - ofs, hint - lastofs
    lastofs += 1
    while lastofs < ofs:  # busca binária no intervalo achado
        m = lastofs + ((ofs - lastofs) >> 1)
        if lt(a[base + m], key):
            lastofs = m + 1
        else:
            ofs = m
    return ofs


def gallop_right(lt, key, a: list, base: int, n: int, hint: int) -> int:
    """Como gallop_left, mas k fica depois dos iguais: a[..k) <= key < a[k..)."""
    p = base + hint
    lastofs, ofs = 0, 1
    if lt(key, a[p]):
        maxofs = hint + 1
        while ofs < maxofs:
            if lt(key, a[p - ofs]):
                lastofs = ofs
                ofs = (ofs << 1) + 1
            else:
                break
        if ofs > maxofs:
            ofs = maxofs
        lastofs, ofs = hint - ofs, hint - lastofs
    else:
        maxofs = n - hint
        while ofs < maxofs:
            if lt(key, a[p + ofs]):
                break
            lastofs = ofs
            ofs = (ofs << 1) + 1
        if ofs > maxofs:
            ofs = maxofs
        lastofs += hint
        ofs += hint
    lastofs += 1
    while lastofs < ofs:
        m = lastofs + ((ofs - lastofs) >> 1)
        if lt(key, a[base + m]):
            ofs = m
        else:
            lastofs = m + 1
    return ofs


# ------------------------------------------------------------------ merges


def merge_lo(st: _Estado, pa: int, na: int, pb: int, nb: int) -> None:
    """Junta A = a[pa:pa+na] e B (logo depois), com na <= nb. Copia A para fora e anda da esquerda."""
    a, lt = st.a, st.lt
    tmp = a[pa:pa + na]
    ia, ib, d = 0, pb, pa

    def corpo() -> str:
        nonlocal ia, ib, d, na, nb
        a[d] = a[ib]
        d += 1
        ib += 1
        nb -= 1
        if nb == 0:
            return "S"
        if na == 1:
            return "B"
        min_gallop = st.min_gallop
        while True:
            acount = bcount = 0
            while True:  # um por um, até um lado ganhar min_gallop vezes seguidas
                if lt(a[ib], tmp[ia]):
                    a[d] = a[ib]
                    d += 1
                    ib += 1
                    bcount += 1
                    acount = 0
                    nb -= 1
                    if nb == 0:
                        return "S"
                    if bcount >= min_gallop:
                        break
                else:
                    a[d] = tmp[ia]
                    d += 1
                    ia += 1
                    acount += 1
                    bcount = 0
                    na -= 1
                    if na == 1:
                        return "B"
                    if acount >= min_gallop:
                        break
            min_gallop += 1
            while True:  # galope, enquanto continuar valendo a pena
                min_gallop -= min_gallop > 1
                st.min_gallop = min_gallop
                k = gallop_right(lt, a[ib], tmp, ia, na, 0)
                acount = k
                if k:
                    a[d:d + k] = tmp[ia:ia + k]
                    d += k
                    ia += k
                    na -= k
                    if na == 1:
                        return "B"
                    if na == 0:
                        return "S"
                a[d] = a[ib]
                d += 1
                ib += 1
                nb -= 1
                if nb == 0:
                    return "S"
                k = gallop_left(lt, tmp[ia], a, ib, nb, 0)
                bcount = k
                if k:
                    a[d:d + k] = a[ib:ib + k]
                    d += k
                    ib += k
                    nb -= k
                    if nb == 0:
                        return "S"
                a[d] = tmp[ia]
                d += 1
                ia += 1
                na -= 1
                if na == 1:
                    return "B"
                if not (acount >= MIN_GALLOP or bcount >= MIN_GALLOP):
                    break
            min_gallop += 1  # penaliza quem saiu do galope
            st.min_gallop = min_gallop

    if corpo() == "S":
        if na:
            a[d:d + na] = tmp[ia:ia + na]
    else:  # CopyB: sobrou 1 de A, que vai depois de todo o resto de B
        a[d:d + nb] = a[ib:ib + nb]
        a[d + nb] = tmp[ia]


def merge_hi(st: _Estado, pa: int, na: int, pb: int, nb: int) -> None:
    """Junta A e B com na > nb. Copia B para fora e anda da direita para a esquerda."""
    a, lt = st.a, st.lt
    tmp = a[pb:pb + nb]
    ia, ib, d = pa + na - 1, nb - 1, pb + nb - 1

    def corpo() -> str:
        nonlocal ia, ib, d, na, nb
        a[d] = a[ia]
        d -= 1
        ia -= 1
        na -= 1
        if na == 0:
            return "S"
        if nb == 1:
            return "A"
        min_gallop = st.min_gallop
        while True:
            acount = bcount = 0
            while True:
                if lt(tmp[ib], a[ia]):
                    a[d] = a[ia]
                    d -= 1
                    ia -= 1
                    acount += 1
                    bcount = 0
                    na -= 1
                    if na == 0:
                        return "S"
                    if acount >= min_gallop:
                        break
                else:
                    a[d] = tmp[ib]
                    d -= 1
                    ib -= 1
                    bcount += 1
                    acount = 0
                    nb -= 1
                    if nb == 1:
                        return "A"
                    if bcount >= min_gallop:
                        break
            min_gallop += 1
            while True:
                min_gallop -= min_gallop > 1
                st.min_gallop = min_gallop
                k = na - gallop_right(lt, tmp[ib], a, pa, na, na - 1)
                acount = k
                if k:
                    d -= k
                    ia -= k
                    a[d + 1:d + 1 + k] = a[ia + 1:ia + 1 + k]
                    na -= k
                    if na == 0:
                        return "S"
                a[d] = tmp[ib]
                d -= 1
                ib -= 1
                nb -= 1
                if nb == 1:
                    return "A"
                k = nb - gallop_left(lt, a[ia], tmp, 0, nb, nb - 1)
                bcount = k
                if k:
                    d -= k
                    ib -= k
                    a[d + 1:d + 1 + k] = tmp[ib + 1:ib + 1 + k]
                    nb -= k
                    if nb == 1:
                        return "A"
                    if nb == 0:
                        return "S"
                a[d] = a[ia]
                d -= 1
                ia -= 1
                na -= 1
                if na == 0:
                    return "S"
                if not (acount >= MIN_GALLOP or bcount >= MIN_GALLOP):
                    break
            min_gallop += 1
            st.min_gallop = min_gallop

    if corpo() == "S":
        if nb:
            a[d - (nb - 1):d + 1] = tmp[0:nb]
    else:  # CopyA: sobrou 1 de B, que vai antes de todo o resto de A
        a[d + 1 - na:d + 1] = a[ia + 1 - na:ia + 1]
        a[d - na] = tmp[ib]


def merge_at(st: _Estado, i: int) -> None:
    a, lt, p = st.a, st.lt, st.pending
    pa, na = p[i][0], p[i][1]
    pb, nb = p[i + 1][0], p[i + 1][1]
    p[i][1] = na + nb
    del p[i + 1]
    # O que de A já é menor que o 1º de B fica onde está.
    k = gallop_right(lt, a[pb], a, pa, na, 0)
    pa += k
    na -= k
    if na == 0:
        return
    # O que de B já é maior que o último de A também.
    nb = gallop_left(lt, a[pa + na - 1], a, pb, nb, nb - 1)
    if nb <= 0:
        return
    if na <= nb:
        merge_lo(st, pa, na, pb, nb)
    else:
        merge_hi(st, pa, na, pb, nb)


def found_new_run(st: _Estado, n2: int) -> None:
    p = st.pending
    if p:
        s1, n1 = p[-1][0], p[-1][1]
        power = powerloop(s1, n1, n2, st.listlen)
        while len(p) > 1 and p[-2][2] > power:
            merge_at(st, len(p) - 2)
        p[-1][2] = power


def merge_force_collapse(st: _Estado) -> None:
    p = st.pending
    while len(p) > 1:
        n = len(p) - 2
        if n > 0 and p[n - 1][1] < p[n + 1][1]:
            n -= 1
        merge_at(st, n)


# ------------------------------------------------------------------ list.sort


def list_sort(lista: list, *, key=None, reverse: bool = False, minrun: str = "classico") -> list:
    """Ordena `lista` no lugar, como `list.sort`. `minrun="pochmann"` imita o CPython 3.15+."""
    if key is None:
        a = lista
        lt = _lt
    else:
        a = [(key(x), x) for x in lista]
        lt = _lt_chave
    n = len(a)
    if n >= 2:
        if reverse:  # inverte antes e depois: mantém a estabilidade com reverse=True
            a.reverse()
        st = _Estado(a, lt, n)
        minruns = (minruns_classico if minrun == "classico" else minruns_pochmann)(n)
        lo, nremaining = 0, n
        while nremaining:
            r = count_run(lt, a, lo, nremaining)
            m = next(minruns)
            if r < m:
                force = nremaining if nremaining <= m else m
                binarysort(lt, a, lo, force, r)
                r = force
            found_new_run(st, r)
            st.pending.append([lo, r, 0])
            lo += r
            nremaining -= r
        merge_force_collapse(st)
        if reverse:
            a.reverse()
    if key is not None:
        lista[:] = [x for _, x in a]
    return lista


def _lt(x, y) -> bool:
    return x < y


def _lt_chave(x, y) -> bool:
    return x[0] < y[0]
