#!/usr/bin/env bash
# exportar_jogo.sh: gera build/MeuProjetinho (executável, dados, som, créditos e licenças), o .zip e o atualizacao.json da Release.
# Fora deste computador: GODOT=<executável> PYTHON=<python> bash tools/exportar_jogo.sh
set -e
cd "$(dirname "$0")/../game"; G=${GODOT:-../.tools/godot/Godot_v4.8-stable_win64_console.exe}; PY=${PYTHON:-../.tools/venv-studio/Scripts/python}; O=../build/MeuProjetinho; mkdir -p $O
[ -s world/regiao.json ] || { echo "FALTA O MUNDO: em studio/, rode python -m mundo.gerar texturas mundo"; exit 1; }
$G --headless --path . --import > /dev/null 2>&1
$G --headless --path . --export-release "Windows" $O/MeuProjetinho.exe 2>&1 | grep -E "ERROR|WARNING" || true
$G --headless --path . -s tests/licencas.gd -- ../build/MeuProjetinho/LICENCAS_TERCEIROS.txt > /dev/null 2>&1
cp ../docs/CREDITOS.txt $O/LEIA-ME.txt
PYTHONUTF8=1 "$PY" ../tools/manifesto.py $O
for f in MeuProjetinho.exe MeuProjetinho.pck projetinho_sound.dll LEIA-ME.txt LICENCAS_TERCEIROS.txt MeuProjetinho.mapa; do [ -s $O/$f ] || { echo "FALTOU $f"; exit 1; }; done
cd ../build; rm -f MeuProjetinho.zip; /c/Windows/System32/tar.exe -a -c -f MeuProjetinho.zip MeuProjetinho; ls -la MeuProjetinho MeuProjetinho.zip
