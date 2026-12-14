"""Tenta achar, por busca em feixe, runs que façam a pilha do Timsort 2002 passar do limite.

O limite: se o invariante (A > B + C e B > C) valesse sempre, e todo run tivesse pelo
menos M = 32 elementos, uma pilha de altura h exigiria pelo menos S(h) elementos, com
os tamanhos crescendo como Fibonacci (M, M+1, 2M+2, ...). A busca acrescenta um run por
vez, escolhendo tamanhos perto das somas dos runs do topo (os que disparam merges), e
guarda as 500 sequências com maior "altura - altura máxima permitida para esse n".

Resultado (10/12/2026): até 120 runs, o melhor valor é 0. A busca não achou estouro.
Rode da raiz:  python -m experimentos.busca_pilha_2002
"""

from __future__ import annotations

from ordenacao import politicas as P

M = 32


def _somas_minimas(h_max: int = 90) -> list[int]:
    S, c = [0], []
    for k in range(h_max):
        c.append(M if k == 0 else (M + 1 if k == 1 else c[-1] + c[-2] + 1))
        S.append(S[-1] + c[-1])
    return S


S = _somas_minimas()


def altura_permitida(n: int) -> float:
    """Altura máxima (contínua) de uma pilha que respeita o invariante com n elementos."""
    h = 0
    while S[h + 1] <= n:
        h += 1
    return h + (n - S[h]) / (S[h + 1] - S[h])


def pilha_apos_colapsos(seq, colapso) -> list[int]:
    """Estado após o último colapso local, antes de juntar a pilha inteira."""
    pilha, res, ini = [], P.Resultado("busca"), 0
    for L in seq:
        pilha.append(P.Run(ini, L))
        ini += L
        colapso(pilha, res)
    return [r.tamanho for r in pilha]


def pilha_2002(seq) -> list[int]:
    return pilha_apos_colapsos(seq, P._colapso_2002)


def buscar(passos: int = 120, feixe: int = 500):
    beam, melhor = [()], (float("-inf"), ())
    for _ in range(passos):
        candidatos = {}
        for seq in beam:
            topo = pilha_2002(seq)[-5:]
            opcoes = {M, M + 1}
            for t in topo:
                opcoes.update(t + d for d in (-1, 0, 1) if t + d >= M)
            for a in range(len(topo)):
                for b in range(a + 1, len(topo)):
                    opcoes.update(topo[a] + topo[b] + d for d in (-1, 0, 1) if topo[a] + topo[b] + d >= M)
            for L in opcoes:
                s = seq + (L,)
                candidatos[s] = len(pilha_2002(s)) - altura_permitida(sum(s))
        ordem = sorted(candidatos.items(), key=lambda kv: kv[1], reverse=True)
        beam = [k for k, _ in ordem[:feixe]]
        if ordem[0][1] > melhor[0]:
            melhor = (ordem[0][1], ordem[0][0])
    return melhor


if __name__ == "__main__":
    valor, seq = buscar()
    print(f"melhor (altura - permitida): {valor:.3f} com {len(seq)} runs, n = {sum(seq)}")
