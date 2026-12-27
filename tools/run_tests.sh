#!/usr/bin/env bash
# run_tests.sh [--import] [carro=<id>] [grupos]: roda os grupos de teste em paralelo. Erro de script ou grupo sem resultado conta como falha.
cd "$(dirname "$0")/../game"; G=../.tools/godot/Godot_v4.8-stable_win64_console.exe; L=../.tools/logs; mkdir -p $L
[ "$1" = "--import" ] && { $G --headless --path . --import > $L/import.log 2>&1; shift; }
CAR=wolks_tairus_200tsi; case "$1" in carro=*) CAR=${1#carro=}; shift;; esac; L=$L/$CAR; mkdir -p $L
GR=${*:-spec dyno road tuning damage rodas rua}; bad=0
for g in $GR; do nice -n 19 timeout 160 $G --headless --path . -s tests/run_tests.gd -- carro=$CAR $g > $L/t_$g.log 2>&1 & done; wait
for g in $GR; do
  grep -vE '^$|^Godot Engine|^RESULTADO' $L/t_$g.log | cut -c1-230 | head -${MAXL:-30}
  if grep -q 'SCRIPT ERROR\|Parse Error' $L/t_$g.log || ! grep -q 'RESULTADO: 0 falha(s), [1-9]' $L/t_$g.log; then bad=1; echo "** grupo $g: REPROVADO"; else echo "** grupo $g: aprovado"; fi
done; exit $bad
