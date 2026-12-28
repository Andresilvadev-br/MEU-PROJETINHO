# Fase 2: arquitetura do mundo aberto e do laboratório

Estado em 27/12/2026. Aqui fica o que foi construído, por quê, e o que ainda não existe.

## Dois modos, um só núcleo mecânico
| | Laboratório Automotivo | Mundo Aberto |
|---|---|---|
| Cena | `scenes/main.tscn` (oficina e dinamômetro) e `scenes/rua/pista.tscn` | `scenes/rua/mundo.tscn`; a oficina é a mesma `main.tscn` |
| Progresso | `user://garagem.json` (também guarda as configurações) | `user://mundo.json` |
| Carrega cidade | não | sim, em volta do carro |

`App.troca_modo()` troca a garagem em uso. `Session`, `VehicleSim`, `BuildResolver` e as peças são exatamente os mesmos nos dois modos; na rua só mudam `sim.on_dyno = false` e `sim.chao`.

- **Projetos** (`modules/garage/projetos.gd`): salvar, montar, duplicar, apagar e voltar ao original, por carro.
- **Original contra modificado** (`modules/dyno/provas.gd`): simula os dois carros fora da thread principal e compara potência, torque, peso, 0–100, 402 m, 80–120 e 100–0.
- **Pista de testes** (`scenes/rua/pista.gd`): reta de 3,2 km com cronômetro automático (`modules/dyno/cronometro.gd`). Não lê nenhum setor da região.

## World Studio (`studio/mundo/`)
Gera a região inteira a partir de `regiao.json` (rio, morros, avenidas, bairros, rodovias, margens). Mesma entrada, mesma saída: `python -m mundo.gerar marca` imprime a soma do que foi gravado e `python -m mundo.validar` confere setores, ligação das vias, piso sob a faixa de quem dirige, obstáculos em pista e acesso aos lugares.

O resultado fica em `game/world/` (cerca de 125 MB) e **não vai para o repositório**: é refeito por `python -m mundo.gerar texturas mundo`, dentro de `studio/`.

- 40 × 40 setores de 256 m (10,24 × 10,24 km). Cada setor tem um arquivo de perto (altura, piso, obstáculos, malhas, árvores) e um de longe.
- Texturas, árvores, construções e letreiros são desenhados por código. Nenhum modelo, foto ou logotipo de terceiros.

- Rotatória é uma via própria, de mão única no sentido anti-horário: o GPS contorna o anel em vez de cortar a ilha.
- Onde duas ruas só dobram, a linha da rota segue a curva que cabe no asfalto de verdade; o gerador testa e escolhe a melhor.

## Direção
| Parte | Arquivo | O que faz |
|---|---|---|
| Física | `modules/physics/vehicle_sim.gd` | 500 passos por segundo. Atraso do pneu, geometria de direção, rolagem, mergulho, sustentação, freio que perde força quente, água na pista |
| Quem dirige | `modules/physics/condutor.gd` | Transforma tecla, alavanca ou volante em esterço e pedais. Três níveis de ajuda. Alivia o volante antes de a traseira sair. Não mexe na física |
| Aderência na curva | `VehicleSim.pega` | Escolha em Ajustes, Dirigir: 1,0 real, 1,2 esportiva (de série), 1,35 máxima. Só na rua; o dinamômetro não usa |
| Textura do piso | `VehicleSim._pisa` | O pneu filtra a textura fina conforme a velocidade; sem isso a carroceria tremia |
| Diferença entre carros | `vehicles/*/physics.json`, bloco `handling` | Pneu, barras, molas, peso e freio de cada um. São estimativas, não medidas de fábrica |
| Câmera | `scenes/rua/camera_rua.gd` | Sete modos, com troca suave, antecipação de curva e campo de visão por velocidade |
| Som | `native/src/som/`, `modules/sound/` | Motor simulado em bancada e tocado em grãos, escape peça por peça, uma fonte por roda, eco das paredes. Ver [AUDIO_ARQUITETURA.md](AUDIO_ARQUITETURA.md) |

**Por que 500 Hz.** `tests/passo.gd` comparou com 1000 Hz no Tairus: em 500 Hz o maior desvio foi 1,6%, em 333 Hz 4,2%, em 250 Hz 9,5% e em 125 Hz a conta estoura. O custo em 500 Hz é 0,78 ms por quadro a 60 FPS.

## Efeitos
| Efeito | Como funciona |
|---|---|
| Marcas de pneu | `modules/world/marcas.gd`: fila de tamanho fixo num só desenho, de 160 a 900 marcas conforme a qualidade |
| Fumaça, poeira e água | Quatro emissores, um por roda, ligados ao escorregamento, ao piso e à chuva |
| Sujeira | Sobe fora do asfalto, mais ainda no molhado; a chuva em pista limpa lava. Fica no save |
| Amassados | Até seis, no ponto da batida e na proporção da pancada, no próprio shader da pintura. **Só visual**: não quebra peça. Conserta na oficina, em Saúde |
| Clima | Limpo, nublado, garoa, chuva, temporal com raio e trovão, neblina. Pode mudar sozinho. A pista molha e seca aos poucos, e perto do encharcado o pneu perde aderência em alta velocidade |

| Farol | Acende sozinho ao escurecer, na chuva e na neblina (dá para desligar em Ajustes). Baixo com 62 m e alto com 130 m de alcance; lanterna, freio e ré clareiam o chão |
| Luz da cidade | Um mapa com a luz dos 4.752 postes da região (`luzes.set`, 543 KB) lido pelos desenhos do chão, das casas e das árvores, mais um ponto brilhante por poste num desenho só. A cidade fica acesa a qualquer distância sem gastar luzes de verdade: só de 2 a 6 delas existem, para clarear o carro |

## Controle de videogame
`core/controle.gd` percebe o controle ao ligar e a qualquer momento depois. Padrão: RT acelera, LT freia, analógico esquerdo vira, analógico direito olha em volta (também por dentro), A freio de mão, X e B marchas, RB câmera, LB olhar para trás, Y usar o lugar, View mapa, Menu pausa. Todo botão pode ser trocado em Ajustes; se já estiver em uso, os dois trocam de lugar. Os menus funcionam só com o controle. Controle desligado no meio solta o acelerador e pausa. Vibra com pneu no limite, piso ruim e batida.

Conferido com um controle simulado (`mundo.tscn -- --roteiro=rua_controle` e `main.tscn -- --roteiro=controle`).

## Desempenho
- Leitura e montagem em `WorkerThreadPool`; a thread principal só pendura nós prontos, com teto de 1,8 ms por quadro.
- A prioridade de carga olha a posição prevista 3,5 s à frente.
- Física lê os mapas de altura e piso direto da memória (`Chao`). Sem setor carregado vale o mapa grosso da região, então o carro nunca cai.
- Origem flutuante: o mundo é recentrado a cada 1,1 km e a posição do carro é em dupla precisão.
- Árvores em MultiMesh por quadrante, dois níveis de detalhe, construções distantes simplificadas, oclusores nos prédios.

**FPS medido com janela em 27/12/2026** (média / 1% pior), Tairus dirigido pelo piloto automático, 12 s por trecho, 1080p, sem limite de quadros, RTX 3060 Laptop, na tomada:

| Qualidade | Cidade | Rodovia | Cidade, noite e temporal | Pista | Pista, noite e temporal |
|---|---|---|---|---|---|
| Baixo | 206 / 92 | 266 / 197 | 184 / 88 | 285 / 194 | 283 / 213 |
| Médio | 175 / 80 | 225 / 165 | 165 / 78 | 282 / 214 | 272 / 190 |
| Alto | 154 / 74 | 166 / 110 | 141 / 70 | 225 / 138 | 219 / 147 |
| Ultra | 122 / 41 | 119 / 81 | 109 / 65 | 190 / 136 | 176 / 123 |

- Meta mínima de 60 FPS cumprida em todos os casos, menos o 1% pior do Ultra na cidade (um engasgo isolado de 53 ms). No Alto a média passa de 120 em todos os trechos.
- No Alto, à noite e com temporal: 4.8 ms de placa de vídeo, 2.4 ms de preparo do desenho, 0.46 ms de física, 653 MB de memória de vídeo e 1767 chamadas de desenho por quadro.
- A placa chegou a 83 °C no fim. Na bateria, em outro computador ou com outro carro os números mudam; não foram medidos.

Repetir: `mundo.tscn` e `pista.tscn` com `-- --roteiro=rua_fps`.

## Tecnologias avaliadas
| Projeto | Licença | Decisão |
|---|---|---|
| bene-proggen-maps | GPL-3.0 | não integrar: obrigaria a licença do jogo inteiro |
| bpy-city | MIT | não usar: resultado genérico, sem identidade brasileira |
| godot-road-generator 0.9.5 | MIT | não usar: as vias já saem do World Studio com física e piso |
| Terrain3D | MIT | não usar: não carrega regiões aos poucos do jeito que o mundo precisa |
| Godot-Easy-Vehicle-Physics, Godot-Advanced-Vehicle, nani-raycast-wheel | MIT | não integrar: seria um segundo motor de física. Serviram para comparar ideias de esterço por velocidade e contraesterço |
| phantom-camera | MIT | não usar: a câmera própria cobre os sete modos |
| engine-sim, FMOD, Steam Audio | várias | não integrar: motivos em [AUDIO_ARQUITETURA.md](AUDIO_ARQUITETURA.md) |
| Sky3D | MIT | não usar: o céu próprio já tem hora, nuvem, lua e clima |
| Godot Jolt | MIT | já vem na Godot; o carro não usa corpos rígidos do motor |
| godot-force-feedback | MIT | adiado: precisa de um volante de verdade para testar com segurança |

## O que não existe ainda
- As cidades litorânea, industrial, serrana, rural e automotiva (têm lugar reservado em `regiao.json`).
- Túnel, viaduto, autódromo e pista de arrancada.
- Dinheiro e compra de carros no mundo aberto: por enquanto os quatro carros estão liberados.
- Estabelecimentos abertos além da oficina e dos postos.
- Retorno de força no volante: a física já calcula o esforço (`sim.volta_nm`), mas nada é enviado ao aparelho. Volante e pedais têm calibração, mas não foram testados com aparelho de verdade.
- Batida que quebra farol, vidro ou peça mecânica: por enquanto só amassa a lataria.
- Gotas de chuva no para-brisa.
