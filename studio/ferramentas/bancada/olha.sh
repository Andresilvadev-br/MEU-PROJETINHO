# olha.sh <id> <prefixo> <args...>
S="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"; R="${S%/*}"; cd "$R"; i=$1; s=$2; shift 2; G=$(ls .tools/godot/Godot_*_console.exe | head -1)
timeout 110 "$G" --path game --resolution 1280x720 -s "$S/ferramentas/bancada/olha.gd" -- --roteiro=nada --carro=$i saida="$S/workspace/$i/$s" "$@" 2>&1 | grep -v "^$\|Godot Eng\|Vulkan\|D3D\|OpenGL" | tail -8
