# MEU PROJETINHO

*Seu carro. Suas regras. Seu projetinho.*

Simulador automotivo brasileiro em 3D. Esta é a Fase 01: a oficina com dinamômetro e quatro carros completos, Wolks Tairus 200TSI, Ronda Cívico 2.0, Jipe Compasso T270 e Fiati Fastbeque T270.

## Jogar
Baixe `MeuProjetinho.zip` na [página de versões](https://github.com/Andresilvadev-br/MEU-PROJETINHO/releases/latest), descompacte em Documentos ou na Área de Trabalho e abra `MeuProjetinho.exe`. Precisa de Windows 10 ou 11 e placa de vídeo com Vulkan. Depois disso, o próprio jogo avisa e se atualiza.

## Abrir pelo código
```powershell
godot --path game
```
Use o Godot 4.8. Na primeira vez, abra a pasta `game` pelo editor para ele importar os modelos.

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
- [Atualizações do jogo](docs/ATUALIZACOES.md)
- [Nomes dos carros](docs/NOMES.md)
- [Conferência de um carro novo](studio/CHECKLIST_CARRO.md)
- [Fontes, ferramentas e licenças](references/README.md)
- [Créditos que acompanham o jogo](docs/CREDITOS.txt)

## Testes
```bash
bash tools/run_tests.sh carro=ronda_civico_20
```
Auditorias em `game/tests/`: `dyno_audit.gd`, `parts_audit.gd` e `sound_audit.gd` com `tools/audita_som.py`.

Dentro do jogo aberto: `--roteiro=telas`, `rodas`, `pecas`, `acabamento`, `fotos` ou `fps`, sempre depois de `--`.
