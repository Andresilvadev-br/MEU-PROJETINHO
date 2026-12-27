# Referências

Aqui ficam registradas as fontes consultadas. Nenhuma foto ou modelo de terceiros está no repositório nem no jogo: as fotos serviram só para medir proporções, em `studio/workspace/`, que não é versionado.

| Uso | Fonte |
|---|---|
| Medidas externas | https://www.volkswagen.co.uk/en/new/taigo/taigo-dimensions.html |
| Medidas externas | https://www.vehiclesizes.com/cars/volkswagen/nivus |
| Fotos para medir proporções (licença de cada foto na página) | https://commons.wikimedia.org/wiki/Category:Volkswagen_Nivus |
| Fotos do modelo 2025 | https://www.webmotors.com.br/wm1/carros/aventura-e-off-road/nivus-2025-galeria-de-fotos-do-suv-da-volkswagen |
| Motor TSI evo | https://www.volkswagen-newsroom.com/en/press-releases/the-compact-all-rounder-tsi-evo-engine-with-a-capacity-of-10-and-15-litres-6695 |
| Jeep Compass 2026, Honda Civic G10 2021 e Fiat Fastback Limited 2026 | dossiês em PDF entregues pelo autor do projeto em 26/12/2026 |
| Medidas de roda (aro, offset, furação, cubo) | https://www.wheel-size.com/, https://tirewheelguide.com/ e https://www.originalwheels.com/ (guias de terceiros; o que não foi confirmado está marcado como estimado) |
| Ficha técnica | as fontes e a confiança de cada número estão em `game/vehicles/<carro>/spec.json`, campos `sources`, `ref` e `conf` |

As fotos enviadas pelo autor e as dos dossiês pertencem a terceiros. Foram usadas só para medir; não entram na geração por IA, no jogo nem no repositório.

## Ferramentas e licenças
| Ferramenta | Licença | Como é usada |
|---|---|---|
| Godot 4.8 | MIT | motor do jogo |
| Blender 5.2 | GPL | montagem dos modelos; a licença não alcança os modelos produzidos |
| numpy, scipy, scikit-image, trimesh, Pillow | BSD e MIT | geometria |
| Blender MCP, Godot MCP | as dos respectivos projetos | só na produção; não acompanham o jogo |
| meshoptimizer / gltfpack 1.3 (github.com/zeux/meshoptimizer) | MIT | reduz as rodas publicadas |
| Fonte embutida do Blender | licença livre, distribuída com o Blender | contorno das letras do pneu |
| Pro-Radial 6.2 (pro-radial.jermesa.com) | GPL v3 | só estudado: não faz o perfil do aro nem fala com as fichas; nada dele foi usado |
| Wheel_generator (github.com/A-D-H-I/Wheel_generator) | MIT | só estudado: a roda é cilindro com palitos, abaixo da qualidade pedida |
| Pacotes de rodas do Sketchfab (DevPoly3D, CC BY 4.0) e lowpoly3dmodels (CC0) | as citadas | só estudados: cerca de mil triângulos por roda, abaixo da qualidade pedida; nenhum modelo foi usado |
| HunyuanDiT 1.1 e Hunyuan3D-2mini-turbo (Tencent) | Tencent Hunyuan Community License | geração 3D local. **Não vale na União Europeia, no Reino Unido e na Coreia do Sul**, nem para produtos com mais de 1 milhão de usuários por mês sem licença própria; o resultado não pode treinar outras IAs |

Este repositório traz só os programas que usam essa IA. Nenhuma peça gerada por ela está aqui: a licença não permite distribuir o resultado em todos os países, e um repositório público abre em todos.

## Ainda não registrado
Strada Ranch e Saveiro Extreme: sem material coletado. São carros futuros.
