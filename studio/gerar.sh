#!/usr/bin/env bash
# gerar.sh [modulos...]: gera a geometria do Tairus em paralelo (atalho para ferramentas/carro.py)
cd "$(dirname "$0")"; m="$*"; PYTHONUTF8=1 ../.tools/venv-studio/Scripts/python ferramentas/carro.py ${CARRO:-wolks_tairus_200tsi} gerar${m:+:${m// /,}}
