# Adaptive ShiversSort e α-merge

O Powersort usa a posição dos runs na entrada para calcular suas potências.
Adaptive ShiversSort e α-merge decidem olhando só os comprimentos de até três
runs no topo da pilha. Ambos juntam runs vizinhos com um merge binário estável.

## Adaptive ShiversSort

O Adaptive ShiversSort de Jugé com c = 1 classifica cada comprimento pelo
expoente da maior potência de dois que cabe nele. Por exemplo, 8 e 15
ficam ambos no nível 3. Dos três runs mais recentes, se o primeiro tiver
nível menor ou igual ao de algum dos outros dois, o algoritmo junta os dois
primeiros. Ao consumir toda a entrada, junta os dois do topo até restar um.

O Teorema 15 limita o custo por n·(H + Δ), com Δ = 24/5 − log₂(5), cerca
de 2,478. Os testes também conferem a ordem dos merges com a regra da
Proposição 18, que escolhe o próximo par olhando a sequência inteira em lugar
de manter uma pilha. [Jugé, SODA 2020](https://arxiv.org/abs/1809.08411)

## α-merge

Com X, Y e Z do fundo ao topo, Buss e Knop disparam um merge se Y for menor
que α vezes Z ou se X for menor que α vezes Y. Quando X é menor que Z, o
par escolhido é X e Y. Nos demais casos, o par é Y e Z. A implementação
fixa α em 7/4, entre a razão áurea e 2, e multiplica os dois lados das
comparações por quatro para manter a aritmética exata.

O limite do Teorema 23 é formulado em função do número de runs. O artigo
traz constantes para α entre a razão áurea e 2. [Buss & Knop, SODA 2019](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/StableMergeSort/StableMergeSort.pdf)

## Na mesma régua

Na entrada com comprimentos exponenciais, Adaptive ShiversSort ficou em 1,046
vez o ótimo binário e α-merge, em 1,054. Na Fibonacci invertida, α-merge
atingiu o custo ótimo e Adaptive ShiversSort ficou em 1,029. As tabelas
mostram também as comparações numa ordenação de dados, usando o mesmo detector
de runs e o mesmo merge binário para todas as políticas. [Resultados reproduzíveis](resultados.md)
