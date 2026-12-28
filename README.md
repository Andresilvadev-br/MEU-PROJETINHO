# MEU PROJETINHO

*Seu carro. Suas regras. Seu projetinho.*

Simulador automotivo brasileiro em 3D. Tem Mundo Aberto, com seis cidades, serra, litoral, rodovias e trilhas, Pista de Testes e Laboratório Automotivo com dinamômetro, no teclado ou no controle de videogame. São dez carros completos: Volkswagen Nivus Highline 200 TSI, Golf GTI 350TSI, Golf GTI 370TSI, Amarok Extreme V6, Saveiro Extreme e Saveiro Trendline, Chevrolet Cruze 1.4T, Honda Civic 2.0, Jeep Compass T270 e Fiat Fastback T270. Projeto independente, sem vínculo com as montadoras; os emblemas são desenhos próprios.

## Jogar
Baixe `MeuProjetinho.zip` na [página de versões](https://github.com/Andresilvadev-br/MEU-PROJETINHO/releases/latest), descompacte em Documentos ou na Área de Trabalho e abra `MeuProjetinho.exe`. Precisa de Windows 10 ou 11 e placa de vídeo com Vulkan. Depois disso, o próprio jogo avisa e se atualiza.

## Abrir pelo código
```powershell
godot --path game
```
Use o Godot 4.8. O mundo não vem pronto no repositório; gere uma vez, com Python 3.12:
```bash
pip install -r studio/requisitos_mundo.txt
cd studio && python -m mundo.gerar texturas mundo
```
Depois abra a pasta `game` pelo editor uma vez, para ele importar os modelos.

## Gerar o executável
```bash
bash tools/exportar_jogo.sh
```
Cria `build/MeuProjetinho/` e `build/MeuProjetinho.zip`, com créditos e licenças. Precisa dos modelos de exportação do Godot 4.8.

## Abrir o Studio
```powershell
.\studio\abrir_studio.ps1
```

## Pastas
| Pasta | O que tem |
|---|---|
| `game/` | o jogo: física, dinamômetro, preparação, danos, som, oficina e interface |
| `game/vehicles/` | um pacote por carro |
| `game/parts/` | rodas, pneus, bancos, volantes e o catálogo de preparação |
| `native/` | som do motor em C++ |
| `studio/` | geração dos modelos 3D |
| `tools/` | testes, catálogo e áudio |
| `docs/` | documentação |

## Documentos
- [Relatório da fase, para análise](docs/RELATORIO_PARA_ANALISE.md)
- [Como criar peças novas](docs/PECAS.md)
- [Rodas, pneus e freios: Projetinho Wheel Studio](docs/RODAS.md)
- [Portas e botões do volante](docs/CABINE.md)
- [Mundo e dirigibilidade: arquitetura e FPS medido](docs/FASE2_ARQUITETURA.md)
- [Atualizações do jogo](docs/ATUALIZACOES.md)
- [Nomes dos carros](docs/NOMES.md)
- [Conferência de um carro novo](studio/CHECKLIST_CARRO.md)
- [Fontes, ferramentas e licenças](references/README.md)
- [Créditos que acompanham o jogo](docs/CREDITOS.txt)

## Testes
```bash
bash tools/run_tests.sh carro=ronda_civico_20
bash tools/roda_rua.sh mundo
bash tools/dinamica.sh
```
Auditorias em `game/tests/`: `dyno_audit.gd`, `parts_audit.gd` e `sound_audit.gd` com `tools/audita_som.py`.

Dentro do jogo aberto: `--roteiro=telas`, `rodas`, `pecas`, `acabamento`, `fotos` ou `fps`, sempre depois de `--`.
