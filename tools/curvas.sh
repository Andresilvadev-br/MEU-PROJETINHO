#!/usr/bin/env bash
# curvas.sh carro=<id> [opções de tests/curvas.gd]: curva de 20 a 120 km/h como o jogador faz.
cd "$(dirname "$0")/../game"; nice -n 5 timeout ${TEMPO:-170} ../.tools/godot/Godot_v4.8-stable_win64_console.exe --headless --path . -s tests/curvas.gd -- "$@" 2>&1 | grep -a "km/h\|ERROR\|^==" | cut -c1-220
