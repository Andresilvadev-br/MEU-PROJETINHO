#!/bin/bash
# Auditoria de todas as peças, desgastes e abusos de cada carro, dividida em partes simultâneas. Uso: bash tools/audita_pecas.sh [partes=4] [carro ...]
cd "$(dirname "$0")/.."; G="$PWD/.tools/godot/Godot_v4.8-stable_win64_console.exe"; N=4; [[ "$1" == partes=* ]] && { N=${1#partes=}; shift; }
C=("$@"); [ ${#C[@]} = 0 ] && for d in game/vehicles/*/; do [ -e "$d/EM_OBRA" ] || C+=("$(basename "$d")"); done
L=$(mktemp -d); for c in "${C[@]}"; do for ((i=0;i<N;i++)); do "$G" --headless --path game -s tests/parts_audit.gd -- carro=$c parte=$i/$N > "$L/$c.$i" 2>&1 & done; done; wait; bad=0
for c in "${C[@]}"; do cat "$L/$c".*  | grep -E "FALHA|SCRIPT ERROR|Parse Error"; f=$(cat "$L/$c".* | grep -cE "FALHA|SCRIPT ERROR|Parse Error"); r=$(cat "$L/$c".* | grep -c "^RESULTADO"); echo "$c: $(cat "$L/$c".* | grep -c '^\[ok\]') ok, $f falha(s), $r de $N partes terminaram"; { [ $f = 0 ] && [ $r = $N ]; } || bad=1; cat "$L/$c".* | grep "relief\|weight\|pistons_forged" | cut -c1-230; done; exit $bad
