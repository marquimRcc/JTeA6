#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec ./run.sh play \
  CONSOLE=series-s \
  VICTORY_OUTPUT=1920x1080 \
  VICTORY_HW_RT=1 \
  VICTORY_FSR=quality \
  VICTORY_FSR_SHARPNESS=0.5 \
  VICTORY_FIDELITYFX_FRAMEGEN=1 \
  VICTORY_FIDELITYFX_FRAMEGEN_DIRECT=1 \
  VICTORY_UI_PLANE=3840x2160
