#!/usr/bin/env bash
# roda_rua.sh [pista|mundo] [argumentos]: piloto automático sem janela, mais rápido que o tempo real.
cd "$(dirname "$0")/../game"; C=${1:-mundo}; shift; L=../.tools/logs/rua_$C.log
nice -n 19 timeout ${TEMPO:-500} ../.tools/godot/Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path . res://scenes/rua/$C.tscn -- --roteiro=rua "$@" > $L 2>&1
grep -avE "^$|^Godot|ObjectDB|cleanup" $L | cut -c1-${LARG:-420} | head -${MAXL:-70}
