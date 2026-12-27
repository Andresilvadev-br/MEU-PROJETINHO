#!/usr/bin/env bash
# regride.sh referencia modulo[:resolucao]...: refaz módulos do Tairus em paralelo e compara com workspace/ref_<referencia>.npz.
# Apaga a saída antes, para uma queda não passar por sucesso.
set -uo pipefail; cd "$(dirname "$0")/../geometry"; PY=../../.tools/venv-studio/Scripts/python; export PYTHONUTF8=1 STUDIO_CORPO=tairus_body STUDIO_OBRA=; W=../workspace; R=$1; shift; F=(); P=()
for q in "$@"; do m=${q%%:*}; h=${q#$m}; rm -f $W/$m.npz; F+=($W/$m.npz); $PY $m.py ${h#:} > $W/log/regride_$m.txt 2>&1 & P+=($!); done
i=0; ruim=0; for q in "$@"; do wait ${P[$i]} || { ruim=1; echo "FALHOU ${q%%:*}"; tail -4 $W/log/regride_${q%%:*}.txt; }; i=$((i+1)); done
[ $ruim = 0 ] && $PY ../ferramentas/compara.py $W/ref_$R.npz "${F[@]}"
