#!/bin/bash
# Abre o Automotive Audio Studio. Com --confere, testa tudo sem janela e sai.
cd "$(dirname "$0")/.."; G=.tools/godot/Godot_v4.8-stable_win64_console.exe
if [ "$1" = "--confere" ]; then exec "$G" --headless --path game res://scenes/estudio_som/estudio.tscn -- --confere; fi
exec "$G" --path game res://scenes/estudio_som/estudio.tscn -- "$@"
