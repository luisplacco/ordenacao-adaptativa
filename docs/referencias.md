# Referências

## Artigos

- J. Ian Munro, Sebastian Wild. **Nearly-Optimal Mergesorts: Fast, Practical Sorting
  Methods That Optimally Adapt to Existing Runs.** ESA 2018.
  [arXiv:1805.04154](https://arxiv.org/abs/1805.04154)
- Nicolas Auger, Vincent Jugé, Cyril Nicaud, Carine Pivoteau. **On the Worst-Case
  Complexity of TimSort.** ESA 2018, LIPIcs 112, 4:1–4:13.
  [arXiv:1805.08612](https://arxiv.org/abs/1805.08612)
- Stijn de Gouw, Jurriaan Rot, Frank S. de Boer, Richard Bubel, Reiner Hähnle.
  **OpenJDK's java.utils.Collection.sort() Is Broken: The Good, the Bad and the Worst
  Case.** CAV 2015, LNCS 9206, pp. 273–289.
  [Springer](https://doi.org/10.1007/978-3-319-21690-4_16)
- Stijn de Gouw, Frank de Boer. **Fixing the Sorting Algorithm for Android, Java and
  Python.** ERCIM News 102, 2015 (resumo do trabalho pelos próprios autores).
  [PDF no CWI](https://ir.cwi.nl/pub/23712/23712A.pdf)
- Sam Buss, Alexander Knop. **Strategies for Stable Merge Sorting.** SODA 2019.
  [arXiv:1801.04641](https://arxiv.org/abs/1801.04641)
- Vincent Jugé. **Adaptive Shivers Sort: An Alternative Sorting Algorithm.** SODA 2020.
  [arXiv:1809.08411](https://arxiv.org/abs/1809.08411)
- William Cawley Gelling, Markus E. Nebel, Benjamin Smith, Sebastian Wild.
  **Multiway Powersort.** ALENEX 2023. [arXiv:2209.06909](https://arxiv.org/abs/2209.06909)
- Donald E. Knuth. **Optimum binary search trees.** Acta Informatica 1, 1971.
  (A otimização usada em `politicas.otimo`.)

## Código e discussões da comunidade

- CPython, `Objects/listsort.txt` e `Objects/listobject.c`:
  <https://github.com/python/cpython/tree/main/Objects>
- bpo-34561, troca pela política do Powersort (2021):
  [python-checkins](https://www.python.org/pipermail/python-checkins/2021-September/172195.html)
- Issue 23515, correção do `merge_collapse` (2015):
  [python-checkins](https://mail.python.org/pipermail/python-checkins/2015-February/134653.html)
- GH-116554 (runs decrescentes com empate), GH-116939 (`binarysort` novo), gh-135551
  (minrun de Pochmann): histórico de `Objects/listsort.txt` no GitHub.
- Universidade de Liverpool, **Liverpool computer scientists improve Python sorting
  function** (12/12/2022):
  [notícia](https://news.liverpool.ac.uk/2022/12/12/liverpool-computer-scientists-improve-python-sorting-function/)
- CWI, **Java bug fixed with formal methods**:
  [notícia](https://www.cwi.nl/en/news/java-bug-fixed-formal-methods-cwi/)
- [Powersort na Wikipedia](https://en.wikipedia.org/wiki/Powersort)
