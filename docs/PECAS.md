# Como criar peças novas

Uma peça nova é **uma pasta nova**. Não precisa mexer em código nem no carro: o jogo lê as pastas ao abrir e coloca a peça no menu.

| Peça | Pasta | Serve em |
|---|---|---|
| Roda | `game/parts/wheels/<id>/` | qualquer carro com a mesma furação |
| Pneu | `game/parts/tires/<id>/` | qualquer roda do aro e da tala certos |
| Banco | `game/parts/seats/<id>/` | qualquer carro com os nós `seat_fl` e `seat_fr` |
| Volante | `game/parts/steering/<id>/` | qualquer carro com o nó `steering` |
| Body kit | `game/vehicles/<carro>/kits/<id>/` | só aquele carro |
| Cor | nenhuma | cores prontas em `customization.json`, ou cor livre no menu |

Toda pasta tem um `part.json` (esquema `projetinho.part/1`) e, menos no pneu, um `model.glb`.

## Roda
```json
{"schema": "projetinho.part/1", "kind": "wheels", "id": "lamina", "name": "Lâmina", "desc": "Dez lâminas direcionais.", "brand": "Roda Viva",
 "model": "model.glb", "model_rim": 18, "model_width": 7.5, "bolt": ["5x100"], "quality": 0.88, "life": 1.0, "level": 1,
 "sizes": [{"rim": 17, "width": 7.0, "price": 3900, "wheel_mass": 20.3}, {"rim": 18, "width": 7.5, "price": 4800, "wheel_mass": 21.0}]}
```
- `model_rim` e `model_width` dizem com que medida o desenho foi feito. O jogo estica o modelo para cada tamanho de `sizes`.
- Centro da roda na origem, eixo no y do Blender, face de fora em +y. Um objeto só, dentro de um vazio chamado `root`.
- Materiais: `rim_face` recebe a cor escolhida pelo jogador; `rim_pocket`, `emblem` e `chrome` não.
- `wheel_mass` é o peso do conjunto roda e pneu, em kg; entra na inércia.

## Pneu
Não tem modelo 3D: a malha é montada a partir da medida, em `modules/garage/tire_mesh.gd`.
```json
{"schema": "projetinho.part/1", "kind": "tires", "id": "rua", "name": "De rua", "tread": "touring", "mu": 1.04, "rolling": 0.0105, "life": 0.7, "price": 2100,
 "mul": {}, "sizes": [{"size": "205/55 R17"}, {"size": "225/45 R18"}]}
```
- Medida nova: acrescente uma linha em `sizes`.
- O jogo calcula a tala aceita, recusa o que não encaixa ou rasparia (limites em `physics.json`, `fitment`) e avisa quando o velocímetro muda.
- Ao trocar a roda, o pneu de diâmetro mais próximo do original é escolhido sozinho.

## Banco, volante e body kit
```json
{"schema": "projetinho.part/1", "kind": "kits", "slot": "wing", "id": "asa_gt", "name": "GT em carbono", "model": "model.glb", "mount": {"wing_gt": "tailgate"}}
```
- `slot` é a opção do menu: `front_kit`, `skirts`, `diffuser`, `wing`, `seats`, `steering`.
- `mount` liga cada objeto do arquivo a um nó do carro. Preso em `tailgate`, por exemplo, abre junto com a tampa.
- `"replace": true` esconde a peça de fábrica daquele ponto.
- `kits` ficam na posição em que foram modelados sobre o carro; bancos e volantes vão para o ponto de montagem.

## Conferir
```powershell
cd D:\JOGO\game; ..\.tools\godot\Godot_v4.8-stable_win64.exe --path . -- --roteiro=pecas
```
O roteiro instala todas as rodas, kits, bancos e volantes e salva fotos em `game/tests/out/`. Ele usa uma garagem de teste, separada da do jogador.
