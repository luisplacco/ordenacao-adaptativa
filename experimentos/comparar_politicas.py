"""Compara as políticas de merge e gera docs/resultados.md.

Rode da raiz do projeto:  python -m experimentos.comparar_politicas
Tudo usa sementes fixas: rodar de novo gera exatamente o mesmo arquivo.
"""

from __future__ import annotations

import sys
import random
from pathlib import Path

from experimentos.altura_pilha import tabela_alturas
from ordenacao import __version__
from ordenacao import politicas as P
from ordenacao.mergesort import ordenar
from ordenacao.runs import entropia, limite_inferior

RAIZ = Path(__file__).resolve().parent.parent
def mil(x: int) -> str:
    """Inteiro com ponto de milhar, como se escreve no Brasil: 714.200."""
    return f"{x:,}".replace(",", ".")


def dec(x: float, casas: int) -> str:
    """Decimal com vírgula: 1,089."""
    return f"{x:.{casas}f}".replace(".", ",")


POLS = [
    "timsort_2002", "timsort_2015", "powersort", "powersort_artigo", "peeksort",
    "adaptive_shiverssort", "alpha_merge", "pares", "esquerda_para_direita",
]
FUNCS = {**P.POLITICAS, "powersort_artigo": lambda c: P.powersort(c, final="artigo")}


def familias():
    rnd = random.Random(2026)
    yield "Runs iguais (256 × 64)", [64] * 256
    yield "Tamanhos uniformes 1..1000 (300 runs)", [rnd.randint(1, 1000) for _ in range(300)]
    yield "Exponencial, média 200 (300 runs)", [max(1, int(rnd.expovariate(1 / 200))) for _ in range(300)]
    yield "Um gigante no fim (299 × 10 + 100.000)", [10] * 299 + [100_000]
    yield "Um gigante no começo (100.000 + 299 × 10)", [100_000] + [10] * 299
    yield "Decrescente (fibonacci invertido)", _fib_invertido(25)
    yield "Pequenos e grandes alternados", [1000 if i % 2 else 3 for i in range(300)]


def _fib_invertido(k):
    f = [1, 2]
    while len(f) < k:
        f.append(f[-1] + f[-2])
    return f[::-1]


def tabela_politicas() -> list[str]:
    linhas = [
        "| Entrada | n | H (bits) | " + " | ".join(POLS) + " |",
        "|---|---:|---:|" + "---:|" * len(POLS),
    ]
    for nome, comp in familias():
        n, H = sum(comp), entropia(comp)
        o = P.otimo(comp).custo
        celulas = []
        for pol in POLS:
            c = FUNCS[pol](comp).custo
            celulas.append(dec(c / o, 3) if o else "—")
        linhas.append(f"| {nome} | {mil(n)} | {dec(H, 2)} | " + " | ".join(celulas) + " |")
    return linhas


def tabela_comparacoes() -> list[str]:
    rnd = random.Random(7)
    n = 50_000
    casos = {
        "Aleatória": [rnd.random() for _ in range(n)],
        "Já ordenada": list(range(n)),
        "Invertida": list(range(n, 0, -1)),
        "Quase ordenada (50 trocas)": _quase(n, 50, rnd),
        "Dente de serra (blocos ordenados de tamanho variado)": _serra(n, rnd),
        "Poucos valores distintos (0..9)": [rnd.randint(0, 9) for _ in range(n)],
    }
    cab = ["timsort_2002", "timsort_2015", "powersort", "peeksort", "adaptive_shiverssort", "alpha_merge"]
    linhas = [
        "| Entrada (n = 50.000) | runs | " + " | ".join(cab)
        + " | `list.sort` real (com galope) | n·log2(n) |",
        "|---|---:|" + "---:|" * (len(cab) + 2),
    ]
    from math import log2

    for nome, dados in casos.items():
        valores, nruns = [], 0
        for pol in cab:
            saida, est = ordenar(dados, politica=pol)
            assert saida == sorted(dados)
            valores.append(mil(est.comparacoes))
            nruns = len(est.runs)
        real = _comparacoes_do_list_sort(dados)
        linhas.append(
            f"| {nome} | {nruns} | " + " | ".join(valores) + f" | **{mil(real)}** | {mil(int(n * log2(n)))} |"
        )
    return linhas


class _Contado:
    __slots__ = ("v",)
    total = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, outro):
        _Contado.total += 1
        return self.v < outro.v


def _comparacoes_do_list_sort(dados) -> int:
    _Contado.total = 0
    sorted(_Contado(x) for x in dados)
    return _Contado.total


def _quase(n, trocas, rnd):
    a = list(range(n))
    for _ in range(trocas):
        i, j = rnd.randrange(n), rnd.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a


def _serra(n, rnd):
    a = []
    while len(a) < n:
        a += sorted(rnd.random() for _ in range(rnd.choice([5, 50, 500, 5000])))
    return a[:n]


def bug_2015() -> list[str]:
    res = P.timsort_2002([120, 80, 25, 20, 30])
    v = res.violacoes[0]
    return [
        f"- Runs de entrada: `[120, 80, 25, 20, 30]`",
        f"- Primeiro merge feito pela regra antiga: `{res.merges[0]}`",
        f"- Pilha depois de `merge_collapse`: `{v.pilha}`",
        f"- Invariante quebrado na posição {v.posicao}: "
        f"{v.pilha[0]} <= {v.pilha[1]} + {v.pilha[2]} = {v.pilha[1] + v.pilha[2]}",
        f"- Com a correção de 2015: violações = `{P.timsort_2015([120, 80, 25, 20, 30]).violacoes}`",
    ]


def frequencia_do_bug() -> list[str]:
    """Quantas sequências aleatórias de runs deixam a pilha de 2002 fora do invariante?"""
    rnd = random.Random(2015)
    total, com_violacao, mais_alta = 10_000, 0, 0
    for _ in range(total):
        r = rnd.randint(5, 80)
        estilo = rnd.choice(["minrun", "exponencial", "misto"])
        if estilo == "minrun":
            comp = [rnd.randint(32, 64) for _ in range(r)]
        elif estilo == "exponencial":
            comp = [32 + int(rnd.expovariate(1 / 300)) for _ in range(r)]
        else:
            comp = [rnd.choice([32, 33, 64, 100, 1000, 5000]) for _ in range(r)]
        a, b = P.timsort_2002(comp), P.timsort_2015(comp)
        if a.violacoes:
            com_violacao += 1
        if a.altura_maxima > b.altura_maxima:
            mais_alta += 1
    return [
        f"- Sequências sorteadas: {mil(total)} (5 a 80 runs, todos com pelo menos 32 elementos)",
        f"- Com o invariante quebrado em algum momento (regra de 2002): **{mil(com_violacao)}** "
        f"({dec(100 * com_violacao / total, 1)} %)",
        f"- Em que a pilha de 2002 ficou mais alta que a de 2015: {mil(mais_alta)}",
        "- Busca dirigida por uma entrada que estoure o limite de altura "
        "(`experimentos/busca_pilha_2002.py`): não achou, até 120 runs.",
    ]


def tabela_varias_vias() -> list[str]:
    linhas = [
        "| Entrada | 2 vias | 3 vias | 4 vias | 8 vias | custo de 4 / custo de 2 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for nome, comp in familias():
        custos = [P.powersort_k(comp, k).custo for k in (2, 3, 4, 8)]
        celulas = [mil(custo) for custo in custos]
        celulas.append(f"{dec(100 * custos[2] / custos[0], 1)} %")
        linhas.append(f"| {nome} | " + " | ".join(celulas) + " |")
    return linhas


def main() -> None:
    corpo = [
        "# Resultados",
        "",
        f"Gerado por `experimentos/comparar_politicas.py` (versão {__version__}, "
        f"Python {sys.version_info[0]}.{sys.version_info[1]}). Sementes fixas: rodar de novo dá o mesmo resultado.",
        "",
        "## 1. Custo de merge relativo ao ótimo",
        "",
        "Cada célula é `custo da política / custo ótimo` (1,000 = perfeito). O ótimo vem da",
        "programação dinâmica em `politicas.otimo`. H é a entropia dos tamanhos dos runs.",
        "`powersort` usa o colapso final do CPython; `powersort_artigo`, o do Algoritmo 2 de Munro & Wild.",
        "",
        *tabela_politicas(),
        "",
        "## 2. Comparações numa ordenação de verdade",
        "",
        "Número de chamadas a `<` feitas por `ordenacao.mergesort.ordenar` (sem galope),",
        "com minrun clássico. A penúltima coluna é o `list.sort` do próprio interpretador (Powersort",
        "com galope; `ordenacao/cpython.py` reproduz esse número exatamente). A última é a referência",
        "n·log2(n) de um mergesort comum. Na entrada invertida o run decrescente é invertido inteiro.",
        "",
        *tabela_comparacoes(),
        "",
        "## 3. O bug de 2015, reproduzido",
        "",
        *bug_2015(),
        "",
        "## 4. Com que frequência o bug aparece",
        "",
        *frequencia_do_bug(),
        "",
        "## 5. Custo do Powersort de várias vias",
        "",
        "Cada célula soma os comprimentos dos runs produzidos por todos os merges.",
        "As quatro colunas usam a mesma lista de comprimentos. A coluna de 2 vias",
        "segue a árvore do artigo. Os números medem o volume de elementos processados",
        "nos merges. Comparações, cópias físicas e tempo dependem da implementação.",
        "",
        *tabela_varias_vias(),
        "",
        "## 6. Altura da pilha após os colapsos locais",
        "",
        "Quatro etapas da construção de de Gouw et al., com trechos de pelo menos 32 elementos.",
        "A medição ocorre depois de processar o último trecho e antes de juntar a pilha inteira.",
        "O limite é a altura máxima compatível com o invariante para esse total de elementos.",
        "",
        *tabela_alturas(),
        "",
    ]
    destino = RAIZ / "docs" / "resultados.md"
    destino.write_text("\n".join(corpo), encoding="utf-8", newline="\n")
    print(f"gravado em {destino}")


if __name__ == "__main__":
    main()
