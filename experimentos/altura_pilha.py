"""Modelo de comprimentos do §4 de de Gouw et al. (2015), com mínimo 32."""

from bisect import bisect_right

from experimentos.busca_pilha_2002 import M, S, pilha_2002, pilha_apos_colapsos
from ordenacao.politicas import _colapso_2015, violacao_do_invariante


def exemplos():
    """Quatro etapas da construção. Cada etapa acrescenta um par à esquerda."""
    # Prefixos da decomposição de X, na ordem em que os blocos se acumulam.
    # Para X4 usamos o intervalo [8m+9, 10m+9] da Proposição 1.
    prefixos = [2 * M + 1, 3 * M + 3, 5 * M + 5]
    x, y = M, M + 4
    entrada = []
    for etapa in range(1, 5):
        if etapa == 1:
            partes = [x]
        elif etapa == 4:
            limites = [0, M + 1, *prefixos, x]
            partes = [b - a for a, b in zip(limites, limites[1:])]
        else:
            # Divisão padrão do artigo, aplicada de trás para frente.
            partes = []
            resto = x
            while resto > 2 * M:
                anterior = resto // 2 + 1
                partes.insert(0, resto - anterior)
                resto = anterior
            partes.insert(0, resto)
        entrada = [y, *partes, *entrada]
        yield entrada
        x = y + partes[0] + 1
        y = x + y + 1


def tabela_alturas():
    linhas = [
        "| Trechos | Elementos | Limite pelo invariante | Regra de 2002 | Regra de 2015 |",
        "|---:|---:|---:|---:|---:|",
    ]
    for entrada in exemplos():
        n = sum(entrada)
        limite = bisect_right(S, n) - 1
        antiga = pilha_2002(entrada)
        corrigida = pilha_apos_colapsos(entrada, _colapso_2015)
        assert violacao_do_invariante(corrigida) is None
        linhas.append(f"| {len(entrada)} | {n} | {limite} | {len(antiga)} | {len(corrigida)} |")
    return linhas


if __name__ == "__main__":
    print("\n".join(tabela_alturas()))
