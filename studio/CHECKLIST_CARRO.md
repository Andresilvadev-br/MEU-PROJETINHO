# Conferência obrigatória de todo carro

Cada item nasceu de um defeito real encontrado no Tairus. Nenhum carro é mostrado antes de passar por aqui, **dentro do jogo** (o Blender mostra os dois lados das faces e esconde furos).

## 1. Proporção, antes de qualquer detalhe
- [ ] Câmeras das fotos calculadas (`geometry/camfoto.py`) e pontos cruzados entre fotos (`geometry/tri.py`).
- [ ] Largura do teto, inclinação das colunas e base do para-brisa medidas, não estimadas.
- [ ] Render na câmera da foto sobreposto à foto: frente, frente 3/4 e traseira 3/4.

## 2. Fechado
- [ ] Capô termina paralelo à base do vidro, sem degrau nem buraco; faixa preta do vidro presente.
- [ ] Todos os vidros existem, inclusive o traseiro.
- [ ] Recorte da tampa completo, até embaixo; lanternas alinhadas dos dois lados da divisa.
- [ ] Rack com pés, na posição medida; limpadores rentes ao vidro em todo o curso.
- [ ] Caixas de roda fechadas até a borda do para-lama, sem ver chão nem lataria por dentro.

## 3. Aberto (portas, capô e tampa)
- [ ] Batente com espessura, coluna central, soleira e borracha em volta de cada vão.
- [ ] Porta com quadro interno, caixilho, borracha, dobradiças e fechadura.
- [ ] Nenhuma peça da porta atravessa o para-lama ou a outra porta no curso inteiro.
- [ ] Nenhuma lataria crua aparece dentro da cabine nem na base do vidro.
- [ ] Nada solto, flutuando ou visto de um lado só.
- [ ] Forro da tampa e do capô encosta na borda da chapa também onde ela é quase deitada.

## 4. Geração
- [ ] Mudou a carroceria: gerar de novo exterior, interior e cofre juntos.
- [ ] Olhar as imagens de `--roteiro=fotos`, `acabamento`, `pecas` e `telas`, uma por uma, só depois de a exportação terminar.
- [ ] Rodas, pneus, bancos, volante e body kits em pastas próprias (`docs/PECAS.md`), nunca dentro do `model.glb` do carro.
- [ ] `--roteiro=fps`: pelo menos 60 FPS de média no Alto em 1080p.

## 5. Lições do SUV e do sedã
- [ ] Curvas de partida da lateral convertidas pelo raio da câmera no plano central (`ferramentas/foto3.py`): a silhueta está mais longe que as rodas.
- [ ] `ferramentas/acerta_forma.py`: primeiro a forma com as câmeras presas, depois tudo junto; conferir a superfície sombreada, não só o contorno (contorno bom com superfície ondulada é ajuste demais).
- [ ] Chapa mais fina que a grade nasce rasgada: calcular grossa e tirar o avesso com `visivel()`.
- [ ] O interior usa `corpo.dentro()`; `raw()` tem um piso falso debaixo dos vidros.
- [ ] Fitas finas (cinto, borracha) em material fora do limite de redução.
- [ ] Aerofólio, racks e kits encostam na lataria em todos os carros (`--roteiro=pecas`).
- [ ] Motor continua ligado depois da puxada e pega na primeira; `--roteiro=troca` passa por todos os carros.
