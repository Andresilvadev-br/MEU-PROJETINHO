#!/usr/bin/env bash
# exportar.sh: monta, grava o pacote e reimporta no jogo (atalho para ferramentas/carro.py)
cd "$(dirname "$0")"; PYTHONUTF8=1 ../.tools/venv-studio/Scripts/python ferramentas/carro.py ${CARRO:-wolks_tairus_200tsi} montar importar
