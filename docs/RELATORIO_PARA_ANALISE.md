# MEU PROJETINHO: relatório das Fases 01 e 02

Atualizado em 27/12/2026. Feito para ser lido sozinho, por exemplo colado no ChatGPT, para analisar o que existe e sugerir o que falta.

## O que é
Simulador automotivo brasileiro em 3D. "Seu carro. Suas regras. Seu projetinho."
A Fase 01 cobre a base, a oficina com dinamômetro e carros completos. A Fase 02, em andamento, traz o mundo aberto e a dirigibilidade. Dinheiro, compra de carros, eventos, trânsito e pedestres ficam para depois, por decisão do autor.

**A versão pública é a 0.2.8 (três picapes novas, nomes reais, emblemas próprios e regulagem de volante e banco), com a Fase 01 e o começo da Fase 02.** Passou nos testes automáticos e foi conferida na tela antes de sair.

- Jogo: Godot 4.8 (GDScript). Som do motor em C++ (GDExtension).
- Carros e oficina: gerados por programas Python próprios e montados no Blender 5.2, pelo Projetinho Studio.
- Peças soltas: podem ser geradas por IA local (HunyuanDiT 1.1 e Hunyuan3D-2mini-turbo) na RTX 3060 Laptop. O jogo não depende de IA para rodar.

## Carros
| Carro | Inspirado em | Motor e câmbio |
|---|---|---|
| Volkswagen Nivus 200TSI | VW Nivus | 1.0 turbo, automático de 6 marchas |
| Honda Civic 2.0 | Honda Civic G10 2021 | 2.0 aspirado, CVT |
| Jeep Compass T270 | Jeep Compass 2026 | 1.3 turbo, automático de 6 marchas |
| Fiat Fastback T270 | Fiat Fastback Limited 2026 | 1.3 turbo, automático de 6 marchas |
| Chevrolet Cruze 1.4T | Chevrolet Cruze Premier 2024 | 1.4 turbo, automático de 6 marchas |
| Volkswagen Golf GTI 350TSI | VW Golf GTI 2019 | 2.0 turbo, dupla embreagem |
| Volkswagen Golf GTI 370TSI | VW Golf GTI 2026 | 2.0 turbo, dupla embreagem |
| Volkswagen Amarok Extreme V6 | VW Amarok V6 Extreme 2026 | 3.0 V6 turbodiesel, automático de 8 marchas, tração permanente nas quatro |
| Volkswagen Saveiro Extreme | VW Saveiro Extreme 2027, cabine dupla | 1.6 aspirado flex, manual de 5 marchas |
| Volkswagen Saveiro Trendline | VW Saveiro Trendline 2027, cabine simples | 1.6 aspirado flex, manual de 5 marchas |

Marca e modelo reais por decisão do autor; os emblemas são desenhos próprios. Projeto independente, sem vínculo com as montadoras.

## O que já funciona
| Parte | Estado |
|---|---|
| Física | Motor aspirado ou turbo, detonação, temperaturas, conversor, câmbio automático e CVT, pneus e freios. Passo de 2 ms. |
| Dinamômetro | Mede na roda e calcula o motor. Mostra cada perda no caminho e avisa quando a embreagem patina. |
| Preparação | Original, Stage 1, 2 e 3 ou montagem livre. Peça incompatível é recusada com o motivo. |
| Danos | Desgaste sem sorteio, peça por peça, com diagnóstico e reparo. |
| Som | Motor sintetizado em tempo real por família de motor; muda com peças e defeitos. |
| Personalização | Cores, acabamento, faixas, insulfilm, body kits, bancos, volante, rodas e pneus por medida. |
| Rodas e pneus | Feitos no Projetinho Wheel Studio: aro, tala, offset, furação, raios, acabamento, parafusos, calota, pneu, disco e pinça saem de uma ficha. Cada medida tem modelo próprio, e massa, inércia, bitola e circunferência entram na física. Detalhes em `docs/RODAS.md`. |
| Cabine | Forro de porta e botões do volante com desenho próprio em cada carro, descritos na ficha. Carro novo já nasce com um conjunto completo. Detalhes em `docs/CABINE.md`. |
| Atualização | O jogo procura versão nova ao abrir, mostra as novidades, baixa só o que mudou, confere e reabre atualizado. A garagem é mantida. Detalhes em `docs/ATUALIZACOES.md`. |
| Studio | Janela própria: imagem, malha por IA, tratamento, separação, materiais, publicação, fila com pausa e cancelamento, ficha e validação do carro, carro novo a partir de um existente. |
| Executável | `MeuProjetinho.exe` para Windows, testado a partir do zip. |

## Fase 02: o que já existe
| Parte | Estado |
|---|---|
| Modos | Mundo Aberto, Laboratório Automotivo e Pista de Testes, com o mesmo núcleo mecânico. Mundo e laboratório têm saves separados. |
| Mundo | Região de 10 × 10 km com uma cidade pronta (Nova Aurora), rodovia duplicada, rodovia simples, estradas de terra, rio com ponte e 142 km de vias. Gerada por programa próprio, sempre igual. |
| Carregamento | Setores de 256 m lidos em segundo plano, à frente do carro. |
| Direção | 500 passos por segundo. Pneu com atraso, transferência de peso, rolagem, mergulho, diferenciais, ABS, tração e estabilidade. Três níveis de ajuda para teclado, controle e volante. |
| Diferenças entre carros | Pneu, suspensão, peso e freio próprios. Os valores são estimativas, não medidas de fábrica. |
| Câmeras | Sete, com troca suave. |
| Controle de videogame | Reconhecido ao ligar, no padrão dos jogos de corrida, com troca de qualquer botão e vibração. Menus funcionam só com ele. |
| Luz à noite | Farol baixo e alto que clareiam a rua, reflexo no asfalto molhado e a cidade inteira acesa a qualquer distância. |
| Som | Motor, câmbio, pneus, vento, piso, água, freio e ré, em tempo real. |
| Efeitos | Marcas de pneu, fumaça, poeira, água, sujeira que acumula, lataria que amassa (só visual). |
| Clima | Limpo, nublado, garoa, chuva, temporal e neblina, com hora correndo. A pista molha, seca e muda a aderência. |
| Projetos | Guardar, montar, duplicar e comparar com o original. |

Detalhes e decisões em `docs/FASE2_ARQUITETURA.md`.

### Conferido sem janela
| Pista de Testes, piloto automático | Tairus | Cívico | Compasso | Fastbeque |
|---|---|---|---|---|
| 0 a 100 km/h (s) | 9,7 | 9,2 | 8,9 | 7,8 |
| 80 a 120 km/h (s) | 6,7 | 5,7 | 5,9 | 4,9 |
| 402 m (s) | 17,2 | 16,8 | 16,7 | 15,9 |
| 100 a 0 km/h (m) | 39,1 | 39,1 | 39,9 | 38,8 |

- Os quatro carros foram da cidade à rodovia e à outra ponta do mapa (cerca de 9 km cada), sem batida e sem faltar chão.
- Mapa conferido por programa: vias ligadas, faixa sempre sobre o asfalto, nenhum poste na pista.
- Física: 0,7 a 0,8 ms por quadro a 60 FPS. Toda a lógica do mundo: cerca de 0,5 ms em média, medida em condições mais leves.
- Entrar e sair dos três modos várias vezes não acumulou memória.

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

### O que falta na Fase 02
1. Cinco das seis cidades, túnel, viaduto, serra, anel viário, autódromo e arrancada.
2. Farol e vidro que quebram, gotas no para-brisa e espelhos com imagem de verdade.
3. Força no volante: a física calcula, mas nada é enviado ao aparelho. Volante e pedais nunca foram testados com aparelho real.

## Medições
### Carros, no etanol
| Teste | Tairus | Cívico | Fastbeque | Compasso |
|---|---|---|---|---|
| Potência no motor, obtida / ficha (cv) | 126,8 / 127,8 | 154,3 / 155,0 | 173,4 / 175,9 | 173,4 / 175,9 |
| Potência na roda (cv) | 95 | 110 | 133 | 130 |
| 0 a 100 km/h, obtido / ficha (s) | 9,9 / 10,0 | 9,5 / 9,9 | 8,0 / 8,5 | 9,2 / 9,8 |
| Velocidade máxima, obtida / ficha (km/h) | 193 / 192 | 196 / 195 | 215 / 210 | 204 / 202 |
| Stage 1, 2 e 3 (cv) | 145, 171, 239 | 164, 175, 258 | 200, 236, 325 | 200, 237, 322 |

A potência medida no rolo difere da potência real do motor simulado em no máximo 3,1%, nos quatro carros e nos dois combustíveis. Os valores de Stage não têm referência externa.

### Desempenho
Executável, 1920x1080, RTX 3060 Laptop, notebook na tomada, parado na oficina. Faixa dos quatro carros e três câmeras:

| Qualidade | Média (FPS) | 1% pior (FPS) |
|---|---|---|
| Baixo | 204 a 267 | 191 |
| Médio | 98 a 127 | 94 |
| Alto (padrão) | 85 a 114 | 82 |
| Ultra | 59 a 77 | 41 |

A meta de 60 FPS é atendida em Alto. Em Ultra fica no limite e cai alguns quadros conforme a placa esquenta. Na bateria não foi medido de novo; antes da otimização, o Tairus fazia 61 a 72 em Alto. Outras placas de vídeo não foram testadas.

### Uso severo simulado
- Original, acelerando fundo com ventilação: nenhuma quebra em 80 minutos.
- Stage 3: mangueira de pressão ou turbina quebra entre 20 e 75 minutos.
- Stage 2 com radiador ruim e sem vento: junta do cabeçote em 9 a 11 minutos, a 124 °C.
- Sem óleo: bielas em cerca de 1 minuto.

## O que falta ou está fraco
1. **Modelos pesados**: 2,8 a 3,1 milhões de triângulos e 52 a 62 MB por carro.
2. **IA só em peças soltas**, na versão local do autor: banco dianteiro, suporte de elevação e carrinho de ferramentas. A carroceria é feita por código, porque a IA não dá precisão de medida suficiente. Textura por IA não foi tentada; os materiais são feitos por código.
3. **Licença da IA**: as peças geradas não podem ser distribuídas na União Europeia, no Reino Unido e na Coreia do Sul. Por isso o repositório público usa um banco feito por código e não traz as outras duas peças.
4. **Detalhes visuais**: serrilhado leve no batente inferior do Compasso; pontos vermelhos nos sensores do para-choque do Compasso; um canto vermelho no protetor traseiro do Tairus.
5. **Torque do Compasso** a 2.000 rpm na gasolina fica perto de 241 N·m; a ficha diz 270.
6. **Aviso de vazamento** pequeno ao fechar o jogo, sem efeito percebido.
7. **Sem assinatura digital**: o Windows pode avisar que o autor é desconhecido.
8. **Só foi testado em um computador.**
9. **Medidas estimadas**: offset e furação das rodas do Tairus e offset das do Compasso não foram confirmados em fonte oficial.
10. **Atualização**: a conferência usa SHA-256 publicado junto do jogo. Sem assinatura digital, a segurança depende da conta do GitHub.

## Direitos
Fotos de terceiros serviram só para medir e não são distribuídas. O desenho é propositalmente muito parecido com carros reais, por decisão do autor, que assumiu o risco. Antes de vender o jogo é preciso avaliar marca e desenho industrial. Ferramentas e licenças em `references/README.md`.

## Perguntas úteis para quem for analisar
- O que ainda falta para esta fase parecer um jogo pronto?
- O gráfico, os testes e os danos estão coerentes com carros reais dessas categorias?
- Quais peças dariam mais vontade de continuar jogando?
- A dirigibilidade descrita está no caminho certo para um jogo entre arcade e simulador?
- Qual das cinco cidades que faltam deveria vir primeiro?
