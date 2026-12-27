#!/usr/bin/env bash
# checa_scripts.sh: importa o projeto sem janela e mostra só erro de script.
cd "$(dirname "$0")/../game"; nice -n 19 timeout 280 ../.tools/godot/Godot_v4.8-stable_win64_console.exe --headless --path . --import 2>&1 | grep -aE "SCRIPT ERROR|Parse Error|Compile Error|ERROR|  at: |warning treated" | sort | uniq -c | head -${1:-40}
