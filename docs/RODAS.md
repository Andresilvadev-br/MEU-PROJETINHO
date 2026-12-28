# Projetinho Wheel Studio

Faz rodas, pneus e freios a partir de uma ficha de números. Fica na aba **Rodas** da janela do Studio.

## Fazer uma roda
1. Abra o Studio (`studio/abrir_studio.ps1`) e clique em **Rodas**.
2. Abra uma roda parecida e clique em **+ Nova roda**.
3. Mude aro, tala, offset, furação, raios, curvatura, largura, espessura, concavidade, acabamento, parafusos, calota, pneu e freio. A prévia em 3D sai em cerca de 10 segundos.
4. **Abrir no Blender** mostra a mesma roda em Geometry Nodes, com controles ao vivo e traços que podem ser arrastados. Rode o texto `salvar_ficha.py` para trazer as mudanças de volta.
5. **Publicar no jogo** gera cada medida à venda, reduz, importa e valida.

Pela linha de comando, a partir da pasta do projeto:
```powershell
.tools\venv-studio\Scripts\python studio\ferramentas\roda_studio.py original publicar fotos
```

## O que é de cada carro
| Carro | Roda | Medida | Offset | Furação | Pneu | Freio dianteiro e traseiro |
|---|---|---|---|---|---|---|
| Wolks Tairus 200TSI | Originais | 17 x 6,5 | 40 (estimado) | 5x100 (estimado) | 205/55 R17 | disco 276, disco 230 |
| Ronda Cívico 2.0 | Décimo | 17 x 7 | 45 | 5x114,3 | 215/50 R17 | disco 282, disco 260 |
| Jipe Compasso T270 | Quina | 18 x 7 | 40 (estimado) | 5x110 | 225/55 R18 | disco 305, disco 278 |
| Fiati Fastbeque T270 | Losango | 18 x 7 | 35 | 5x98 | 215/45 R18 | disco 305, tambor 203 |

A fonte de cada número está em `game/vehicles/<carro>/spec.json`, campos `wheels.*`. Os freios de cada carro ficam em `freios`, na ficha `studio/veiculos/<carro>.json`.

## Como o jogo usa
- Cada aro e tala tem o próprio modelo; nada é esticado.
- O pneu é montado na hora, pela medida, com três níveis: blocos completos e inscrições de perto, só os canais de longe e uma casca simples para a sombra.
- `rim_mass` é a massa do aro em kg. Com o pneu, ela muda o peso do carro e a inércia da roda, calculada por partes (banda, laterais, talões, aro e disco).
- Offset menor joga a roda para fora e aumenta a bitola em duas vezes a diferença.
- Raio e circunferência saem da medida do pneu.

## Arquivos
| Arquivo | O que faz |
|---|---|
| `studio/rodas/<id>.json` | a ficha |
| `studio/geometry/roda.py`, `pneu.py`, `freio.py` | a geometria |
| `studio/ferramentas/roda_studio.py` | prévia, publicação e fotos |
| `studio/blender/roda_nos.py`, `roda_render.py` | Geometry Nodes e estúdio de fotografia |
| `game/parts/tires/desenhos.json`, `letras.json` | desenhos da banda e letras do pneu |
| `game/modules/garage/tire_mesh.gd` | o pneu dentro do jogo |

Teste: `bash tools/run_tests.sh carro=<id> rodas`. Fotos no jogo: roteiro `rodas`.
