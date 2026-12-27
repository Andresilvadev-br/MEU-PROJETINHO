#!/usr/bin/env bash
# ver_malha.sh entrada.glb [opções]: folha com quatro vistas em workspace/ver_<nome>.png
cd "$(dirname "$0")"; B=(../.tools/blender/*/blender.exe); n=$(basename "${1%.*}"); f=$1; shift; mkdir -p workspace/ver
"${B[0]}" -b --factory-startup -P blender/ver_malha.py -- "$f" workspace/ver/$n liso=1 "$@" 2>&1 | grep -E "MEDIDAS|Error"
ffmpeg -y -loglevel error $(for v in 3q frente esquerda tras; do echo -i workspace/ver/${n}_$v.png; done) -filter_complex hstack=4 workspace/ver_$n.png
