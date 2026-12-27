#!/usr/bin/env bash
# gera e renderiza: preview.sh <resolucao> <vistas>; monta tudo em uma folha de contato
cd "$(dirname "$0")"; W=workspace; mkdir -p $W; B=(../.tools/blender/*/blender.exe)
../.tools/venv-studio/Scripts/python geometry/${CORPO:-tairus_body}.py ${1:-.012} || exit 1
rm -f $W/pv_*.png; "${B[0]}" -b --factory-startup -P blender/preview.py -- $W/body_preview.npz "$(cygpath -m $PWD)/$W/pv" ${2:-tq_f,lado,frente,tq_r} 2>&1 | grep -E 'Error|Traceback|line ' 
ffmpeg -y -loglevel error $(for v in $(echo ${2:-tq_f,lado,frente,tq_r} | tr , ' '); do echo -n "-i $W/pv_$v.png "; done) -filter_complex "$(n=$(echo ${2:-tq_f,lado,frente,tq_r} | tr , '\n' | wc -l); [ $n = 1 ] && echo null || ([ $n = 2 ] && echo hstack=2 || echo "xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0"))" $W/sheet.png
