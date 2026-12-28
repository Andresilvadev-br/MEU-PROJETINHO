# Dirigibilidade: auditoria, correções e medições

Pedido do autor: **Operation Advanced Vehicle Dynamics** (28/12/2026). Prioridade absoluta: qualidade da direção, realismo convincente e fluidez. Estilo simcade. Regras: achar a causa real, sem inflar aderência nem animar a carroceria de mentira; um motor de física só; cada carro diferente; medir antes e depois; não declarar pronto sem prova; não publicar sem o aval do autor.

## Por que parecia "carro de plástico"
| Causa medida | Antes | Agora |
|---|---|---|
| O alisamento do movimento existia, mas lia uma variável sempre em zero | carro tremia 51 mm por quadro a 100 km/h | 0,5 mm |
| Barra estabilizadora somada duas vezes | Fastbeque inclinava 1,40° a 0,4 g | 1,83° |
| O curso do analógico acabava cedo: meio analógico já pedia quase tudo | a 80 km/h: 0,52 / 0,90 / 0,97 / 0,97 g para 1/4, 1/2, 3/4 e todo o pedido | progressivo; no jogo, 0,34 / 0,64 g com 1/4 e 1/2 do analógico |
| O controle de estabilidade pedia mais giro do que o pneu dá e freava em curva comum | agia em 51% do tempo com meio pedido (Fastbeque, 80 km/h) | 0% até 3/4; cerca de 36% com tudo virado |
| A câmera girava junto com o carro e escondia o giro | 5,3° visíveis a 80 km/h | 7,3° |
| Batente da suspensão era uma parede | força entrava de uma vez | borracha progressiva, a partir de 70% do curso |

A aderência **não** foi aumentada: o limite do Fastbeque é o mesmo da 0.2.6 (0,96 a 0,97 g). A 80 km/h isso dá uma curva de raio perto de 50 m; esquina de cidade (10 a 20 m) continua pedindo freio, como na vida real.

## Cada carro (80 km/h, tudo virado, asfalto seco; `tools/curvas.sh` e `tools/telemetria.py`)
| Carro | g máximo | inclina por g | deriva frente / trás |
|---|---|---|---|
| Golfe 350 | 1,07 | 4,0° | 8,7° / 8,6° |
| Golfe 370 | 1,07 | 4,4° | 8,6° / 8,6° |
| Cívico | 1,07 | 4,5° | 10,7° / 9,5° |
| Cruzeiro | 1,06 | 4,9° | 9,7° / 9,8° |
| Ônique RS | 1,01 | 5,8° | 10,4° / 10,1° |
| Fastbeque | 1,00 | 6,0° | 9,0° / 8,6° |
| Tairus | 1,00 | 6,3° | 10,2° / 9,9° |
| Compasso | 0,93 | 6,8° | 9,7° / 9,4° |

Testado de 20 a 120 km/h com o pé segurando, solto e no fundo. Teclado e chuva foram conferidos a 80 km/h: na chuva o limite cai para 0,72 a 0,82 g. Carro novo precisa de `steering.sub_g` em `physics.json` (graus por g, o `sub` de `tests/dinamica.gd`).

## Pneu
Temperatura da banda e do ar, pressão pela temperatura, aderência pela temperatura (cheia de 40 a 105 °C) e desgaste também de lado. Medido em `tests/pneu_calor.gd`: 60 a 67 °C após 4 min a 100 km/h; 76 a 87 °C após 60 s no limite. São estimativas de engenharia, não medições dos pneus reais.

## Telemetria
F4 (ou segurar o direcional para cima > Telemetria) mostra; F5 grava CSV em `user://telemetria`. `python tools/telemetria.py a.csv b.csv` compara (NumPy e SciPy).

## Matriz de tecnologias
Classes: **AV** ativa e validada; **AN** ativa, não validada por completo; **NI** não instalada; **R** redundante ou incompatível.

| Tecnologia | Licença | Classe | Prova ou motivo |
|---|---|---|---|
| Física própria (`vehicle_sim.gd`, 500 passos/s) | nossa | AV | `run_tests.sh`, `dinamica.sh`, `curvas.sh`; 0,46 a 0,94 ms por quadro |
| Pacejka com escorregamento combinado, sensibilidade à carga, relaxação | nossa | AV | `tire_model.gd` |
| Ackermann, barras, geometria anti-mergulho, batente, complacência | nossa | AV | `vehicle_sim.step` |
| Bekker/Wong para chão mole | nossa | AV | `solo.gd`, `tests/atola.gd` |
| Modelo Brush | - | R | mesma função do Pacejka; seriam dois pneus |
| VehicleBody3D, Jolt para o carro | MIT | R | o carro não usa corpo rígido da engine |
| Easy Vehicle Physics, Advanced Vehicle, Nani Raycast Wheel | MIT | R | seria um segundo motor de carro; não foram medidos lado a lado |
| Project Chrono | BSD-3 | NI | serviria só de referência; ainda não comparado |
| ABS, TC, ESC, repartição de freio | nossa | AV | `dinamica.gd` com e sem ESC |
| Interpolação do movimento | nossa | AV | estava inativa; corrigida e testada em `rua_curva` |
| C++17/GDExtension | - | AV | som e música do Windows. Física em C++ não compensa: menos de 1 ms por quadro |
| NumPy, SciPy, Numba | BSD | AV | geração do mapa, som, telemetria |
| CUDA | NVIDIA | AN | só na IA de peças; o jogo não usa |
| AgX, SSAO, TAA, FSR 2, MSAA | MIT (Godot) | AN | `ceu.gd`, `rua.gd`; FSR 2 só com escala abaixo de 100% |
| Sonda de reflexo do carro (`entorno.gd`) | nossa | AV | fotos e `materiais_carro.tscn` |
| Materiais Poly Haven | CC0 | AV | ver `CREDITOS.txt` |
| Streaming por setor, MultiMesh, alcance por distância, oclusor | nossa/Godot | AN | `fluxo_mundo.gd`, `setor_dados.gd`; ainda há troca visível entre níveis |
| FastNoiseLite | MIT | AV | poeira, já vem na Godot |
| meshoptimizer (gltfpack) | MIT | AV | rodas, só na produção |
| Terrain3D, Road Generator, ProtonScatter, Sky3D | MIT | R | o gerador próprio e o céu próprio já fazem; sem medição lado a lado |
| GodotOceanWaves | MIT | NI | avaliar com o litoral |
| Basis Universal | Apache | NI | as texturas já usam BPTC; avaliar pelo tamanho do download |
| Tracy, RenderDoc, PresentMon | BSD / MIT / MIT | NI | falta instalar; hoje mede-se com `rua_fps` |

## Desempenho (1080p nativo, RTX 3060 Laptop, na tomada; duas passadas: Tairus / Fastbeque)
| Qualidade | Trecho | FPS médio | 1% pior |
|---|---|---|---|
| Alto | cidade | 151 / 139 | 61 / 61 |
| Alto | rodovia | 161 / 142 | 109 / 96 |
| Alto | cidade, noite, chuva | 122 / 117 | 39 / 60 |
| Ultra | cidade | 91 / 108 | 22 / 61 |
| Ultra | rodovia | 106 / 102 | 67 / 68 |
| Ultra | cidade, noite, chuva | 93 / 86 | 51 / 54 |

A média passa de 60 em tudo. O 1% pior ficou abaixo de 60 no Ultra e na primeira passada do Alto à noite, com um engasgo de 123 ms no Ultra da cidade. A meta de 144 **não** foi atingida em todos os casos. A placa chegou a 84 °C.

## O que falta
- Aprovação do autor dirigindo: nenhum teste automático mede "gostoso de dirigir".
- Massa da roda separada da carroceria na vertical; cambagem; pressão ainda não muda a aderência (só é mostrada).
- Som de batente e rangido de suspensão; câmera com intensidade configurável por efeito.
- Volante de verdade nunca testado. Tracy, RenderDoc, PresentMon e comparação com Chrono.
