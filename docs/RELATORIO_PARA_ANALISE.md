# MEU PROJETINHO: relatório da Fase 01

Atualizado em 27/12/2026. Feito para ser lido sozinho, por exemplo colado no ChatGPT, para analisar o que existe e sugerir o que falta.

## O que é
Simulador automotivo brasileiro em 3D. "Seu carro. Suas regras. Seu projetinho."
A Fase 01 cobre a base, a oficina com dinamômetro e carros completos. Cidade, rodovia e economia ficam para depois.

- Jogo: Godot 4.8 (GDScript). Som do motor em C++ (GDExtension).
- Carros e oficina: gerados por programas Python próprios e montados no Blender 5.2, pelo Projetinho Studio.
- Peças soltas: podem ser geradas por IA local (HunyuanDiT 1.1 e Hunyuan3D-2mini-turbo) na RTX 3060 Laptop. O jogo não depende de IA para rodar.

## Carros
| Carro | Inspirado em | Motor e câmbio |
|---|---|---|
| Wolks Tairus 200TSI | VW Nivus | 1.0 turbo, automático de 6 marchas |
| Ronda Cívico 2.0 | Honda Civic G10 2021 | 2.0 aspirado, CVT |
| Jipe Compasso T270 | Jeep Compass 2026 | 1.3 turbo, automático de 6 marchas |
| Fiati Fastbeque T270 | Fiat Fastback Limited 2026 | 1.3 turbo, automático de 6 marchas |

Os três últimos nomes são provisórios.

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
| Atualização | O jogo procura versão nova ao abrir, mostra as novidades, baixa só o que mudou, confere e reabre atualizado. A garagem é mantida. Detalhes em `docs/ATUALIZACOES.md`. |
| Studio | Janela própria: imagem, malha por IA, tratamento, separação, materiais, publicação, fila com pausa e cancelamento, ficha e validação do carro, carro novo a partir de um existente. |
| Executável | `MeuProjetinho.exe` para Windows, testado a partir do zip. |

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
4. **Detalhes visuais**: serrilhado leve no batente inferior do Compasso e no sulco do volante do Fastbeque; pontos vermelhos nos sensores do para-choque do Compasso; um canto vermelho no protetor traseiro do Tairus.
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
- O que deve abrir a Fase 02?
