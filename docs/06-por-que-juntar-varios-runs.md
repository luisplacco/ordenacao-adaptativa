# Por que juntar vários runs de uma vez?

Com quatro runs de 64 elementos, o Powersort binário faz dois merges de 128 e
mais um de 256. Um merge de quatro vias produz os 256 elementos numa única etapa.
O custo de merge cai de 512 para 256. Essa conta mede quantos elementos passam pelos
merges. O tempo e a quantidade de comparações dependem de como cada merge é feito.

## Uma fronteira, vários cortes possíveis

O Powersort binário encontra o primeiro nível em que os centros de dois runs
vizinhos caem em metades distintas. Para k vias, cada divisão tem k partes.
Normalizamos os centros para o intervalo [0, 1) e contamos os dígitos em base k até
eles divergirem. A posição do primeiro dígito diferente é a potência da fronteira.
O simulador extrai os dígitos por divisão inteira, inclusive quando um centro cai
exatamente numa divisão.

A mesma potência pode separar várias fronteiras consecutivas. A pilha
preserva o empate até chegar uma potência menor. Nesse momento, o grupo com
a potência mais alta vira um único merge. No fim, os grupos restantes são
processados do topo para o fundo. Cada grupo de fronteiras separa até k runs.

A referência dos testes constrói a árvore descrita no Algoritmo 1: procura a menor
potência no intervalo, divide em **todas** as fronteiras com essa potência e repete
em cada trecho. Ela calcula os dígitos de outra forma e visita os filhos da esquerda
para a direita. O simulador acompanha essa árvore também no fim da pilha. Por
exemplo, com comprimentos [3, 1, 1] e base 3, as potências são [1, 2], e o último
grupo deve juntar os dois runs unitários antes do merge final.

## Quanto muda?

O Teorema 3.3 limita o custo em **n·H/log₂(k) + 2n**. Dobrar a base de 2 para 4
divide por dois o termo com entropia. A parcela linear continua sendo relevante
quando quase todos os elementos já estão num único run.

Na [tabela 5 dos resultados](resultados.md#5-custo-do-powersort-de-várias-vias),
quatro vias usaram 50,0% do custo binário nos runs iguais e 92,2% quando quase
toda a entrada estava num run gigante. Na sequência de Fibonacci invertida,
três vias custaram 549.857 e quatro custaram 574.604. As divisões em bases
diferentes podem agrupar os centros de formas diferentes, então a ordem dos
custos pode mudar de uma entrada para outra.

Os números são de um simulador de comprimentos. O artigo também implementa o
merge de várias vias e mede o tempo de execução. [Cawley Gelling et al., ALENEX 2023](https://arxiv.org/abs/2209.06909)
