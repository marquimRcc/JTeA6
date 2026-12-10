#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${BENCH_OUT:-$ROOT/local/bench-rx6750xt/$(date +%Y%m%d-%H%M%S)}"
REPEATS="${BENCH_REPEATS:-3}"
SECONDS_PER_RUN="${BENCH_SECONDS:-180}"
mkdir -p "$OUT"

die() { echo "ERRO: $*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || die "comando ausente: $1"; }
need vulkaninfo
need mangohud
need timeout

if [[ ! -x "$ROOT/run.sh" ]]; then die "execute este script dentro do checkout VIctory-xmem"; fi

{
  date --iso-8601=seconds
  uname -a
  lscpu | grep -E 'Model name|Socket|Core|Thread' || true
  free -h
  lspci | grep -Ei 'vga|3d|display|amd|radeon' || true
  vulkaninfo --summary 2>&1 || true
} > "$OUT/hardware.txt"

run_case() {
  local case_name="$1" fsr="$2" run_no="$3"
  local case_dir="$OUT/${case_name}-run${run_no}"
  mkdir -p "$case_dir"
  echo "[bench] $case_name / repetição $run_no"
  timeout --signal=INT --kill-after=15s "${SECONDS_PER_RUN}s" \
    env MANGOHUD=1 \
      MANGOHUD_CONFIG="fps,frametime,frame_timing,gpu_stats,gpu_temp,gpu_power,ram,vram,cpu_stats,output_folder=$case_dir" \
      VICTORY_OUTPUT=1920x1080 VICTORY_FSR="$fsr" \
      VICTORY_BVH_BUILDER=0 VICTORY_FIDELITYFX_FRAMEGEN=0 \
      VICTORY_CARD_PULL=0 ./run.sh play 2>&1 | tee "$case_dir/game.log" || true
}

for fsr in performance quality; do
  for run_no in $(seq 1 "$REPEATS"); do
    run_case "1080p-fsr-${fsr}" "$fsr" "$run_no"
  done
done

REPORT="$OUT/summary.txt"
{
  echo "RX 6750 XT benchmark"
  echo "output=1920x1080 repeats=$REPEATS seconds_per_run=$SECONDS_PER_RUN"
  echo "root=$ROOT"
  echo
  find "$OUT" -maxdepth 2 -type f | sort
  echo
  grep -RihE 'fps|frame|frametime|percentile|gpu busy|vram' "$OUT" --include='*.log' --include='*.csv' 2>/dev/null || true
} > "$REPORT"
echo "Concluído. Relatório: $REPORT"
