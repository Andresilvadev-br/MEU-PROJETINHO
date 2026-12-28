# fotos_interior.sh "npz;npz" nós vista... : várias fotos do interior do Ônique num processo só -> workspace/v_q.png
S="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"; R="${S%/*}"; cd "$S"; N=$1; NOS=$2; shift 2; L=""; A=()
for v in "$@"; do case $v in
 motorista) c="2.33,.0,1.22:1.52,.10,.80:26";; volante) c="2.28,.37,1.06:1.75,.37,.84:45";; console) c="2.20,.05,1.30:1.80,0,.56:32";; carona) c="2.35,-.25,1.20:1.55,-.42,.82:30";; banco) c="1.15,-.35,1.25:2.25,.33,.80:40";; tras) c="1.75,0,1.45:3.05,0,.80:28";;
 porta) c="1.95,.10,1.15:2.05,-.75,.75:24";; porta_t) c="2.75,.10,1.15:2.85,-.75,.75:24";; dono) c="1.70,1.35,1.30:1.95,.0,.80:24";; quadro) c="2.05,.37,1.02:1.50,.37,.90:45";; costas) c="3.0,.1,1.25:2.25,.35,.80:30";; *=*) c="${v#*=}"; v="${v%%=*}";; esac
 A+=("$v=$c"); L="$L p_$v.png"; done
B=$(ls -d $R/.tools/blender/*/blender.exe | head -1); "$B" -b --factory-startup -P ferramentas/bancada/previa_v.py -- "$N" "$NOS" "$S/workspace/p_" "${A[@]}" 2>&1 | grep -i "error\|DEFIN\|trace\|line"
cd workspace; PYTHONUTF8=1 $R/.tools/venv-studio/Scripts/python ../ferramentas/bancada/folha.py v_q.png 2 950 $L
