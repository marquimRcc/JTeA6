#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
CARD_DEV="/sys/class/drm/card0/device"
CPU_GOV_FILE="/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"
PREV_GOV="$(cat "$CPU_GOV_FILE" 2>/dev/null || echo powersave)"
SET_CPU_PERF=0

cleanup() {
    if (( SET_CPU_PERF == 1 )) && [[ -x /usr/libexec/cpugovctl ]]; then
        pkexec /usr/libexec/cpugovctl set "$PREV_GOV" >/dev/null 2>&1 || true
    fi
}
trap cleanup EXIT

# 1. Sobe CPU para performance sem pedir senha (via polkit/GameMode cpugovctl)
if [[ -x /usr/libexec/cpugovctl ]] && command -v pkexec >/dev/null 2>&1; then
    if pkexec /usr/libexec/cpugovctl set performance >/dev/null 2>&1; then
        SET_CPU_PERF=1
    fi
fi

# 2. Mantém GPU DPM em auto (evita hard freeze no bus reset da RX 6750 XT)
if [[ -x /usr/libexec/gpuclockctl ]] && command -v pkexec >/dev/null 2>&1; then
    if [[ "$(cat "$CARD_DEV/power_dpm_force_performance_level" 2>/dev/null || echo auto)" != "auto" ]]; then
        pkexec /usr/libexec/gpuclockctl 0 set auto >/dev/null 2>&1 || true
    fi
fi

# 3. Ativa o MangoHud com o perfil atual do RegataOS (canto superior direito; Right Shift + F12 alterna)
if [[ -f "$HOME/.config/regataos-gcs/MangoHud.conf" ]]; then
    export MANGOHUD=1
    export MANGOHUD_CONFIGFILE="$HOME/.config/regataos-gcs/MangoHud.conf"
elif [[ -f "$HOME/.config/MangoHud/MangoHud.conf" ]]; then
    export MANGOHUD=1
    export MANGOHUD_CONFIGFILE="$HOME/.config/MangoHud/MangoHud.conf"
fi

CUR_GOV="$(cat "$CPU_GOV_FILE" 2>/dev/null || echo '?')"
CUR_DPM="$(cat "$CARD_DEV/power_dpm_force_performance_level" 2>/dev/null || echo '?')"
CUR_MCLK="$(grep '\*' "$CARD_DEV/pp_dpm_mclk" 2>/dev/null || echo '?')"
PWM_MODE="$(cat "$CARD_DEV"/hwmon/hwmon*/pwm1_enable 2>/dev/null | head -n1 || echo '?')"
CORECTRL_ON=0
pgrep -x corectrl >/dev/null 2>&1 && CORECTRL_ON=1

if [[ "$PWM_MODE" == "2" ]]; then
    FAN_DESC="automático (firmware)"
elif [[ "$PWM_MODE" == "1" && "$CORECTRL_ON" == "1" ]]; then
    FAN_DESC="CoreCtrl (curva ativa)"
elif [[ "$PWM_MODE" == "1" && "$CORECTRL_ON" == "0" ]]; then
    FAN_DESC="ALERTA: manual travada sem CoreCtrl!"
else
    FAN_DESC="modo=$PWM_MODE"
fi

echo "==> [VIctory-xmem Pre-Check]"
echo "    Sessão   : ${XDG_SESSION_TYPE:-desconhecida} (${WAYLAND_DISPLAY:-${DISPLAY:-?}})"
echo "    CPU gov  : $CUR_GOV"
echo "    GPU DPM  : $CUR_DPM"
echo "    VRAM     : $CUR_MCLK"
echo "    Fan GPU  : $FAN_DESC"
echo "    MangoHud : ${MANGOHUD:-0} (${MANGOHUD_CONFIGFILE:-padrão})"

# 4. Inibe esmaecimento/bloqueio de tela no KDE Wayland/X11
INHIBIT_PREFIX=()
if command -v kde-inhibit >/dev/null 2>&1; then
    INHIBIT_PREFIX=(kde-inhibit --power --screenSaver)
fi

cd "$ROOT"
"${INHIBIT_PREFIX[@]}" ./run.sh play "$@"
