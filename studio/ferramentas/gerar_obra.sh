#!/usr/bin/env bash
# gerar_obra.sh <corpo> <obra> modulo[:resolucao]...: gera em paralelo os módulos de um carro novo; mostra só a última linha e as falhas.
set -uo pipefail; cd "$(dirname "$0")/../geometry"; PY=../../.tools/venv-studio/Scripts/python; export PYTHONUTF8=1 STUDIO_CORPO=$1 STUDIO_OBRA=$2; W=../workspace/log; shift 2; P=(); for q in "$@"; do m=${q%%:*}; h=${q#$m}; $PY $m.py ${h#:} > $W/o_$m.txt 2>&1 & P+=($!); done
i=0; r=0; for q in "$@"; do m=${q%%:*}; if wait ${P[$i]}; then tail -n 1 $W/o_$m.txt; else r=1; echo "FALHOU $m"; tail -n 5 $W/o_$m.txt; fi; i=$((i+1)); done; exit $r
