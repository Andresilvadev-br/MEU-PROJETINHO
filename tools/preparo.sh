#!/usr/bin/env bash
# preparo.sh [carro=<id>]: confere se cada peça muda a direção do jeito esperado, sem janela.
cd "$(dirname "$0")/../game"; L=../.tools/logs/preparo.log
nice -n 19 timeout ${TEMPO:-900} ../.tools/godot/Godot_v4.8-stable_win64_console.exe --headless --path . -s tests/preparo.gd -- "$@" > $L 2>&1
grep -avE "^$|^Godot|ObjectDB|cleanup" $L | cut -c1-${LARG:-300} | head -${MAXL:-140}
