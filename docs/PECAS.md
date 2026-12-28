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
Use a aba **Rodas** do Studio: ela escreve a pasta inteira. O passo a passo está em [RODAS.md](RODAS.md). Para trazer uma roda pronta de fora:
```json
{"schema": "projetinho.part/1", "kind": "wheels", "id": "lamina", "name": "Lâmina", "desc": "Dez lâminas direcionais.", "brand": "Roda Viva",
 "bolt": ["5x100"], "main": "rim_face", "offset": 40, "quality": 0.88, "life": 1.0, "level": 1,
 "sizes": [{"rim": 17, "width": 7.0, "price": 3900, "rim_mass": 10.4, "model": "aro17_7.glb"}]}
```
- Um arquivo por medida, em tamanho real. Centro da tala na origem, eixo no z do Godot, face de fora em -z.
- `main` é o material que recebe a cor escolhida pelo jogador. "De fábrica" mantém o acabamento original.
- `rim_mass` é o peso só do aro, em kg; entra no peso do carro e na inércia. `offset` é o ET em mm.

## Pneu
Não tem modelo 3D: a malha é montada a partir da medida, em `modules/garage/tire_mesh.gd`.
```json
{"schema": "projetinho.part/1", "kind": "tires", "id": "rua", "name": "De rua", "tread": "touring", "mu": 1.04, "rolling": 0.0105, "life": 0.7, "price": 2100,
 "mul": {}, "sizes": [{"size": "205/55 R17"}, {"size": "225/45 R18"}]}
```
- Medida nova: acrescente uma linha em `sizes`.
- O jogo calcula a tala aceita, recusa o que não encaixa ou rasparia (limites em `physics.json`, `fitment`) e avisa quando o velocímetro muda.
- `agua` e `terra` (1 = igual ao pneu de rua) dizem quanto o tipo segura a mais ou a menos no molhado e fora do asfalto.
- A medida também conta: pneu mais largo que o de fábrica segura mais e rola pior; lateral mais baixa responde mais rápido.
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
cd game; ..\.tools\godot\Godot_v4.8-stable_win64.exe --path . -- --roteiro=pecas
```
O roteiro instala todas as rodas, kits, bancos e volantes e salva fotos em `game/tests/out/`. Ele usa uma garagem de teste, separada da do jogador.
