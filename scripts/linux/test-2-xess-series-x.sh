#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec ./run.sh play \
  CONSOLE=series-x \
  VICTORY_OUTPUT=1920x1080 \
  VICTORY_PRESET=medium \
  VICTORY_HW_RT=1 \
  VICTORY_FSR=0 \
  VICTORY_XESS=quality \
  VICTORY_FIDELITYFX_FRAMEGEN=0 \
  VICTORY_FIDELITYFX_FRAMEGEN_DIRECT=0 \
  VICTORY_UI_PLANE=0
