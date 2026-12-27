#!/usr/bin/env bash
# dinamica.sh [carro=<id>] [fixo]: mede a dirigibilidade dos carros, sem janela.
cd "$(dirname "$0")/../game"; L=../.tools/logs/dinamica.log
nice -n 19 timeout ${TEMPO:-400} ../.tools/godot/Godot_v4.8-stable_win64_console.exe --headless --path . -s tests/dinamica.gd -- "$@" > $L 2>&1
grep -avE "^$|^Godot|ObjectDB|cleanup" $L | cut -c1-${LARG:-900} | head -${MAXL:-120}
