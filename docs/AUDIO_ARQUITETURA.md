# Som dos carros: como funciona

Refeito em 27 e 28 de dezembro de 2026. Substitui o sintetizador antigo (`synth.h`), que foi apagado.

## O que a auditoria do som antigo mostrou
| Medida | Som antigo | O que isso quer dizer |
|---|---|---|
| Semelhança entre os carros de quatro cilindros | 0,82 a 0,97 (1 é igual) | pareciam o mesmo carro |
| Semelhança entre um ciclo do motor e o seguinte | 0,947 a 0,986 | repetia como disco riscado |
| Energia entre 2 e 8 kHz | 0,75% a 2,4% | som fechado, sem metal nem ar |

Ficou do antigo: a ligação com a física, a multimídia, as músicas e os sons da oficina e da tela. O resto foi trocado.

## Do metal ao alto-falante
1. **Bancada** (`native/src/som/gas.h`, `bancada.cpp`; roda fora do jogo). Simula o motor de verdade: pressão em cada cilindro, válvulas, e as ondas de gás andando nos dutos. Cada motor tem ficha própria em `game/audio/motores/<motor>.json`: cilindros, ordem de ignição, diâmetro, curso, taxa, comandos, dutos, turbina. Uma grade de até 14 rotações por 8 pressões de coletor.
2. **Banco** (`tools/som/gera.py` → `<motor>.som`, cerca de 4 MB). Guarda os ciclos simulados, comprimidos 5 para 1. Turbina maior tem banco próprio (`_g`), porque o gás passa de outro jeito.
3. **Grãos** (`granular.h`). No jogo, cada ciclo do virabrequim toca um ciclo do banco, sorteado entre vários e misturado entre rotações e cargas vizinhas. O giro muda sem emenda.
4. **Peças** (`acustica.h`, `modules/sound/acustica.gd`). O escape é montado peça por peça, da turbina à ponteira: tubo, catalisador, câmara, lã, ressonador, cada um com medida. Trocar o abafador muda a geometria, não o volume. A admissão funciona igual.
5. **Estrutura, turbina, alívio, injetor, corrente, câmbio** (`motor.h`), cada um em camada própria, com volume e posição próprios.
6. **Rodas, freio, suspensão, vento e chuva** (`rodagem.h`): uma fonte por roda, seguindo o piso e o escorregamento daquela roda.
7. **Ouvido**: por fora, distância, direção da ponteira e Doppler; por dentro, a perda da carroceria por frequência, com vidro, porta, capô e forração.
8. **Lugar** (`modules/sound/ambiente.gd`): procura paredes e pontes em volta e devolve ecos no ponto certo, com o atraso certo.

A ficha de cada carro é `game/vehicles/<id>/acustica.json`: qual motor, escape, admissão, cabine, câmbio, buzina e volumes.

## O que muda com cada peça
| Peça | O que muda no som |
|---|---|
| Módulo (estágios) | mais pressão e carga, e daí mais som; estalos só nos mapas que os têm |
| Downpipe | catalisador menor ou nenhum, tubo maior |
| Escapamento e abafador | câmaras viram tubo reto com lã, ou só tubo |
| Filtro e admissão fria | a caixa deixa passar mais, ou some |
| Turbina maior | outro banco de motor, assobio e sopro maiores |
| Válvula de alívio | recirculada quase não se ouve; aberta sopra ao tirar o pé |
| Pistão forjado | bate com o motor frio e some quando esquenta |
| Alívio de peso | sem forração, a cabine segura menos barulho |

## Tecnologias analisadas
Conferidas em 27 de dezembro de 2026.
| Tecnologia | Licença | Decisão |
|---|---|---|
| FMOD Studio e a extensão utopia-rise | proprietária; grátis para independentes abaixo de US$ 200 mil por ano, com cadastro e logotipo | não usar: prende o jogo a um contrato e exigiria conta do autor |
| Engine Simulator (ange-yaghi) | MIT | só a ideia de simular antes e tocar depois. Projeto parado; nenhum código copiado |
| Steam Audio 4.8.1 e a extensão godot-steam-audio 0.3.1 | Apache-2.0 e MIT | não usar agora: a extensão é alfa, feita para a Godot 4.4, e o autor avisa que pode cair. O eco próprio cobre o mundo atual |
| Granular-Synthesis-for-Engine-Audio (Jonas-Hack) | sem licença | não se pode copiar; a síntese granular daqui é própria |
| Compressão no estilo do QOA | QOA é MIT | implementação própria |
| Gravações de carros reais | depende de cada uma | nenhuma usada. `tools/som/importa.py` aceita gravação própria ou com licença escrita |

## Ferramentas
| Para | Comando |
|---|---|
| Abrir o Automotive Audio Studio | `bash tools/estudio_som.sh` (`--confere` testa sem janela) |
| Gerar os bancos que mudaram | `.tools/venv-studio/Scripts/python -X utf8 tools/som/gera.py [motor]` |
| Compilar a extensão | `bash tools/som/dll.sh` |
| Refazer portas, chaves, buzina e pancada | `.tools/venv-studio/Scripts/python -X utf8 tools/som/efeitos.py` |
| Transformar gravação em banco | `tools/som/importa.py` |
| Conferir tudo | `tests/som_check.gd`; `tests/sound_audit.gd` com `tools/audita_som.py`; `tests/som_fps.gd` |

## Carro novo
1. Motor que já existe: só o `acustica.json`, com o escape e a cabine **daquele** carro. Motor novo: a ficha em `game/audio/motores/` e `gera.py`.
2. `tests/som_check.gd -- carro=<id>` e, com todos, `tools/audita_som.py`: o carro tem de soar diferente dos outros.
3. Ouvir no Studio de som, original e Stage 3, por fora e por dentro.

## Limites
- As medidas de escape, admissão e cabine são **estimativas** pelo tipo de peça e pelo tamanho do carro. Não são medidas de fábrica nem gravações.
- Os testes medem diferença, estalo, volume e custo. Se soa *bem*, só o ouvido de quem joga diz.
- Compasso e Fastbeque usam o mesmo motor na vida real, então dividem o banco; muda o escape, a admissão e a cabine.
- O som das portas e tampas é o mesmo conjunto para todos, mais grave em carro mais pesado.
- Túnel e garagem funcionam no Studio, mas ainda não existem no mundo. Cinto só tem som; não há cinto desenhado.
- Ar-condicionado tem camada pronta, mas o jogo ainda não tem o botão que o liga.
