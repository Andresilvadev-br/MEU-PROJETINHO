# Botões do volante e forro das portas

Os dois são montados a partir da ficha do carro, `studio/veiculos/<id>.json`. Um carro novo sem esses blocos já nasce com um conjunto completo padrão.

## Teclas (`volante`)
`esq` e `dir` são os lados de quem dirige. Cada um é uma lista de módulos que preenche a moldura do volante, e as frestas acompanham o contorno dela.

| Módulo | O que faz | `teclas` |
|---|---|---|
| `grade` | linhas de teclas, de cima para baixo | `[["fone:verde"], ["desliga:vermelho"]]` |
| `setas` | quatro direções em volta de uma tecla | `[cima, baixo, lado do aro, lado da almofada, centro]` |
| `redondo` | seletor redondo com aro metálico | igual a `setas` |

`faixa: [0, 0.35]` diz quanto da moldura o módulo ocupa, de 0 (almofada) a 1 (aro). Cada tecla recebe um símbolo, uma palavra curta ou dois separados por `|`; `:verde` e `:vermelho` mudam a cor do símbolo e `!` deixa a tecla vermelha.

Símbolos: `cima baixo esq dir mais menos fone desliga voz som piloto faixa dist lista estrela prox ant vidro trava espelho partida`. Novos entram em `SIMB`, em `studio/geometry/comandos.py`. Os símbolos acendem junto com as lanternas.

## Portas (`porta`)
| Campo | O que é |
|---|---|
| `topo`, `faixa`, `centro`, `braco` | material de cada parte |
| `l1`, `l2`, `l3` | divisas entre topo, faixa, centro e base: pontos `[u, distância abaixo do vidro em metros]`, com `u` de 0 (frente) a 1 (traseira) |
| `l4` | vinco da parte de baixo |
| `filete`, `costura`, `aro`, `bisel` | material do filete, da linha, do aro do alto-falante e da maçaneta |
| `gomos` | `[largura, inclinação]` do acolchoado; 0 desliga |
| `puxador` | `forma` (`oval`, `reto`, `asa`), posição `u` e `v`, meia largura `a` e meia altura `b` |
| `braco_v` | contorno do braço de apoio |
| `teclas`, `teclas_carona`, `teclas_tras` | teclas de cada porta, com os módulos acima |
| `falante`, `bolso` | posição e tamanho |
| `tras` | o que muda só na porta traseira |

## Ver sem montar o carro
```
STUDIO_CORPO=<corpo> STUDIO_OBRA=<pasta> python studio/geometry/interior.py portas
blender -b -P studio/blender/previa_no.py -- portas_teste.npz "door_fl" saida.png x,y,z x,y,z 33
```
O resultado final sempre é conferido dentro do jogo com `--roteiro=porta`.
