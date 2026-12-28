# so_fora.sh <id> <corpo> <h> <vistas> [modulos]: gera os módulos pedidos (padrão: só o exterior) e fotografa
S="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"; R="${S%/*}"; cd "$S"; id=$1; export STUDIO_CORPO=$2 STUDIO_OBRA=$1 PYTHONUTF8=1; P=$R/.tools/venv-studio/Scripts/python; B=$(ls -d $R/.tools/blender/*/blender.exe | head -1); M=${5:-exterior}
[ "$3" = 0 ] || $P geometry/exterior.py $3 2>&1 | tail -15 
E=$($P -c "import json;print(json.load(open('veiculos/$id.json',encoding='utf8'))['eixos'])"); T=$($P -c "import json;t=json.load(open('veiculos/$id.json',encoding='utf8'))['textos'];t['letreiros']=[q for q in t['letreiros'] if 'enginebay' in '$M' or q['no']!='valve_cover'];print(json.dumps(t))")
"$B" -b --factory-startup -P blender/assemble.py -- modulos=$M views=$4 pre=foto eixos=$E "textos=$T" 2>&1 | grep -i "error\|saved\|traceback" | grep -v HIP
