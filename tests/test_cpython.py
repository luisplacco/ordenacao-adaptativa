"""O porte de `ordenacao/cpython.py` faz as MESMAS comparações que o list.sort real?

Cada item é embrulhado num objeto que conta as chamadas a `__lt__`. Os dois lados
ordenam cópias iguais; conferimos o número de comparações, a sequência exata de
pares comparados e a ordem final dos objetos (que prova a mesma estabilidade).
Roda da 3.13 em diante: as regras de run mudaram na 3.13; a 3.15 trocou o minrun
(o porte usa então `minrun="pochmann"`).
"""

import random
import sys

import pytest

from ordenacao.cpython import list_sort

pytestmark = pytest.mark.skipif(
    not ((3, 13) <= sys.version_info[:2] < (3, 16)),
    reason="porte conferido contra o CPython 3.13, 3.14 e 3.15",
)

MINRUN = "pochmann" if sys.version_info[:2] >= (3, 15) else "classico"


class Item:
    __slots__ = ("v", "id", "log")

    def __init__(self, v, id_, log):
        self.v, self.id, self.log = v, id_, log

    def __lt__(self, outro):
        self.log.append((self.id, outro.id))
        return self.v < outro.v


def embrulhar(valores):
    log = []
    return [Item(v, i, log) for i, v in enumerate(valores)], log


def entradas():
    rnd = random.Random(2026)
    yield "vazia", []
    yield "um", [1]
    yield "dois", [2, 1]
    yield "ordenada", list(range(500))
    yield "invertida", list(range(500, 0, -1))
    yield "aleatoria_pequena", [rnd.random() for _ in range(63)]
    yield "aleatoria", [rnd.random() for _ in range(5000)]
    yield "poucos_valores", [rnd.randint(0, 3) for _ in range(3000)]
    yield "iguais", [7] * 1000
    yield "decrescente_com_empates", sorted([rnd.randint(0, 50) for _ in range(2000)], reverse=True)
    yield "serra", [x for _ in range(30) for x in sorted(rnd.random() for _ in range(rnd.randint(1, 400)))]
    yield "blocos_para_galope", list(range(0, 4000, 2)) + list(range(1, 4000, 2))
    yield "quase_ordenada", _quase(rnd)
    yield "gigante_e_pequenos", list(range(10000)) + [rnd.random() * 10000 for _ in range(300)]
    for k in range(20):
        n = rnd.choice([10, 64, 65, 100, 1000, 2112, 3000])
        yield f"misto_{k}", [rnd.choice([rnd.random(), rnd.randint(0, 9), k]) for _ in range(n)]


def _quase(rnd):
    a = list(range(4000))
    for _ in range(40):
        i, j = rnd.randrange(4000), rnd.randrange(4000)
        a[i], a[j] = a[j], a[i]
    return a


@pytest.mark.parametrize("nome,valores", list(entradas()), ids=[n for n, _ in entradas()])
@pytest.mark.parametrize("reverse", [False, True])
def test_mesmas_comparacoes_que_o_list_sort(nome, valores, reverse):
    real, log_real = embrulhar(valores)
    nosso, log_nosso = embrulhar(valores)
    real.sort(reverse=reverse)
    list_sort(nosso, reverse=reverse, minrun=MINRUN)
    assert len(log_nosso) == len(log_real)
    assert log_nosso == log_real  # mesmos pares, na mesma ordem
    assert [x.id for x in nosso] == [x.id for x in real]


def test_com_key_tambem_bate():
    rnd = random.Random(9)
    valores = [rnd.randint(0, 20) for _ in range(3000)]
    log_real, log_nosso = [], []
    real = list(range(len(valores)))
    nosso = list(range(len(valores)))
    real.sort(key=lambda i: Item(valores[i], i, log_real))
    list_sort(nosso, key=lambda i: Item(valores[i], i, log_nosso), minrun=MINRUN)
    assert log_nosso == log_real
    assert nosso == real
