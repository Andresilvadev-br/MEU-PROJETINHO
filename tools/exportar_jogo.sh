#!/usr/bin/env bash
# exportar_jogo.sh: gera build/MeuProjetinho (executável, dados, som, créditos e licenças) e o .zip para distribuir.
set -e
cd "$(dirname "$0")/../game"; G=../.tools/godot/Godot_v4.8-stable_win64_console.exe; O=../build/MeuProjetinho; mkdir -p $O
$G --headless --path . --import > /dev/null 2>&1
$G --headless --path . --export-release "Windows" $O/MeuProjetinho.exe 2>&1 | grep -E "ERROR|WARNING" || true
$G --headless --path . -s tests/licencas.gd -- ../build/MeuProjetinho/LICENCAS_TERCEIROS.txt > /dev/null 2>&1
cp ../docs/CREDITOS.txt $O/LEIA-ME.txt
for f in MeuProjetinho.exe MeuProjetinho.pck projetinho_sound.dll LEIA-ME.txt LICENCAS_TERCEIROS.txt; do [ -s $O/$f ] || { echo "FALTOU $f"; exit 1; }; done
cd ../build; rm -f MeuProjetinho.zip; /c/Windows/System32/tar.exe -a -c -f MeuProjetinho.zip MeuProjetinho; ls -la MeuProjetinho MeuProjetinho.zip
