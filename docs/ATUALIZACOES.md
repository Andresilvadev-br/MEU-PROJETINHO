# Atualizações do jogo

Ao abrir, o jogo procura versão nova nas Releases do GitHub. Se houver, o menu mostra as novidades, o tamanho do download e o botão **Atualizar agora**. Ele baixa, confere, fecha e reabre sozinho já na versão nova. Para isso, a versão nova abre de uma pasta provisória (`user://atualizacao`), espera a antiga fechar e se instala no lugar dela. A garagem do jogador fica em outra pasta e não é tocada.

- Baixa só os trechos que mudaram. O arquivo `MeuProjetinho.mapa`, junto do jogo, diz o que já está instalado; sem ele, baixa tudo.
- Tudo é conferido por SHA-256. Se a internet cair ou o arquivo vier errado, nada muda.
- Sem internet, o jogo abre normalmente e não mostra nada.
- Em Configurações dá para desligar a procura ou procurar na hora.
- O jogo não envia dados do jogador. Ele só lê o arquivo `atualizacao.json` da página do projeto.

## Publicar uma versão
1. Mude `config/version` em `game/project.godot` e os dois campos de versão em `game/export_presets.cfg`.
2. Escreva as novidades no começo de `game/novidades.json`, com a mesma versão.
3. No ramo `publico`, envie o código e crie a etiqueta:
```powershell
git tag v0.2.1; git push origin v0.2.1
```
O GitHub monta o jogo e cria a Release com o zip, os arquivos soltos e o `atualizacao.json`. Quem já tem o jogo recebe o aviso ao abrir.
