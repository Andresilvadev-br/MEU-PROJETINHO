#!/usr/bin/env bash
# render.sh <modulos> <vistas> <prefixo> [args extras]: renderiza o que já foi gerado e monta a folha
cd "$(dirname "$0")"; W=workspace${STUDIO_OBRA:+/$STUDIO_OBRA}; B=(../.tools/blender/*/blender.exe); M=$1; V=$2; P=${3:-as}; shift 3; rm -f $W/${P}_*.png $W/sheet_$P.png
for t in 1 2 3 4; do "${B[0]}" -b --factory-startup -P blender/assemble.py -- modulos=$M views=$V pre=$P "$@" 2>&1 | grep -E 'Error|Traceback|line [0-9]|SEM DEF' | grep -v HIP; [ -s $W/${P}_${V##*,}.png ] && break; done      # o Blender às vezes cai ao sair do Cycles: tenta de novo
I=(); for v in ${V//,/ }; do I+=("$W/${P}_$v.png"); done; n=${#I[@]}; C=2; [ $n = 1 ] && C=1; [ $n -gt 4 ] && C=3
../.tools/venv-studio/Scripts/python ferramentas/folha.py $W/sheet_$P.png $C $((C==1?1280:C==2?960:800)) "${I[@]}"
