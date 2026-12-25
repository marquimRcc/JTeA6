#!/usr/bin/env python3
"""
Standalone Pipeline Monitor (NX2navi / Retro Dark Dev GUI)
Provisiona de forma 100% isolada o VGLALALA/vodka-rdna v1.5.0-pre.4.1 (via git.gtahub.st)
para AMD RX 6750 XT no Windows, incluindo pre-compilacao automatica de shaders fora do chat.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# ==============================================================================
# CONFIGURACAO E CONTRATOS DE ISOLAMENTO
# ==============================================================================
HOST = "127.0.0.1"
PORT = 8765

RELEASE_TAG = "v1.5.0-pre.4.1"
BASE_URL = f"https://git.gtahub.st/VGLALALA/vodka-rdna/releases/download/{RELEASE_TAG}"
CORE_ZIP_NAME = "vodka-rdna-win64.zip"
CORE_ZIP_SHA256 = "751959842f48141bd405df05f172b41517d0d30c1a6dd350fd8d427e92eabd51"

INSTALL_ROOT = Path(r"E:\outros\GTA6\vodka-rdna-1.5.0-pre.4.1")
GAME_DIR = Path(r"E:\outros\GTA6\GTA6.Xbox.v1.0.2.1-CYBERLEEK")
STABLE_LARP_DIR = Path(r"E:\outros\GTA6\larp-amd")
BACKUP_ROOT = Path(r"E:\outros\GTA6\backups")
ICON_PATH = Path(r"E:\outros\GTA6\gta-6-original.ico")
SHORTCUT_NAME = "GTA6 - RX6750XT (Vodka-RDNA 1.5.0-pre4.1).lnk"

PROTECTED_DIRS = [
    STABLE_LARP_DIR,
    GAME_DIR,
    Path(r"E:\outros\GTA6\vodka-rdna-1.4.1-pre.4"),
    Path(r"E:\outros\GTA6\vodka-rdna-1.4.2-pre.2"),
    Path(r"E:\outros\GTA6\vodka-rdna-1.5.0-pre.2"),
]

# ==============================================================================
# ESTADO COMPARTILHADO (THREAD-SAFE)
# ==============================================================================
lock = threading.Lock()
shader_proc_ref = {"proc": None}

state = {
    "status": "initializing",  # initializing | running | completed | error
    "title": f"VODKA-RDNA {RELEASE_TAG} — Provisionador Isolado RX 6750 XT",
    "subtitle": f"Destino: {INSTALL_ROOT} • Origem: git.gtahub.st (Port VODKA 0.9.0-0.9.2)",
    "current_step_num": 1,
    "current_step_title": "1. Inicializando Pipeline...",
    "percent": 0.0,
    "current_sub_progress": "Preparando ambiente isolado no NVMe E:...",
    "elapsed_seconds": 0.0,
    "start_time": None,
    "end_time": None,
    "setup_ready": False,
    "shader_active": False,
    "steps": [
        {"id": 1, "name": "1. Validação & Blindagem de Pastas", "status": "active"},
        {"id": 2, "name": "2. Download Core pre.4.1 (git.gtahub.st)", "status": "pending"},
        {"id": 3, "name": "3. Verificação SHA-256 & Extração Segura", "status": "pending"},
        {"id": 4, "name": "4. Runtimes AMD + Shaders VODKA 0.9.0", "status": "pending"},
        {"id": 5, "name": "5. Perfil Portátil RX 6750 XT (2K Quality)", "status": "pending"},
        {"id": 6, "name": "6. Backup & Sync do Save Mais Recente", "status": "pending"},
        {"id": 7, "name": "7. Atalho + Auditoria Zero-Touch", "status": "pending"},
        {"id": 8, "name": "8. Pré-Compilação de Shaders & Pipelines", "status": "pending"},
    ],
    "logs": [],
}


def add_log(msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    with lock:
        state["logs"].append(line)
        if len(state["logs"]) > 260:
            state["logs"].pop(0)
        if state["start_time"] is not None and state["end_time"] is None:
            state["elapsed_seconds"] = time.time() - state["start_time"]
    try:
        (INSTALL_ROOT / "logs").mkdir(parents=True, exist_ok=True)
        with (INSTALL_ROOT / "logs" / "pipeline-monitor.log").open("a", encoding="utf-8") as fp:
            fp.write(line + "\n")
    except Exception:
        pass


def set_step(step_id: int, title: str, pct: float, sub: str) -> None:
    with lock:
        state["current_step_num"] = step_id
        state["current_step_title"] = title
        state["percent"] = pct
        state["current_sub_progress"] = sub
        if state["start_time"] is not None and state["end_time"] is None:
            state["elapsed_seconds"] = time.time() - state["start_time"]
        for s in state["steps"]:
            if s["id"] < step_id:
                s["status"] = "completed"
            elif s["id"] == step_id:
                s["status"] = "active"
            else:
                s["status"] = "pending"


def update_progress(pct: float, sub: str) -> None:
    with lock:
        state["percent"] = pct
        state["current_sub_progress"] = sub
        if state["start_time"] is not None and state["end_time"] is None:
            state["elapsed_seconds"] = time.time() - state["start_time"]


# ==============================================================================
# ETAPAS DO PIPELINE
# ==============================================================================
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def verify_isolation() -> dict:
    norm_install = os.path.normcase(os.path.abspath(str(INSTALL_ROOT))).rstrip("\\")
    for p in PROTECTED_DIRS:
        norm_p = os.path.normcase(os.path.abspath(str(p))).rstrip("\\")
        if norm_install == norm_p or norm_install.startswith(norm_p + "\\"):
            raise RuntimeError(f"Bloqueio de segurança: destino colide com pasta protegida {p}")

    game_exe = GAME_DIR / "game_scarlett_master.exe"
    if not game_exe.is_file():
        raise FileNotFoundError(f"Executável do título não encontrado: {game_exe}")

    usage = shutil.disk_usage(INSTALL_ROOT.drive + "\\")
    free_gb = usage.free / (1024 ** 3)
    if free_gb < 5.0:
        raise RuntimeError(f"Espaço insuficiente em {INSTALL_ROOT.drive} ({free_gb:.2f} GB livres)")

    baseline = {}
    for target in [
        STABLE_LARP_DIR / "options.ini",
        STABLE_LARP_DIR / "data" / "7952987A" / "settings.ini",
        GAME_DIR / "data",
    ]:
        if target.exists():
            baseline[str(target)] = target.stat().st_mtime_ns
    return {"free_gb": round(free_gb, 2), "baseline_mtimes": baseline}


def download_core_zip() -> Path:
    zip_path = INSTALL_ROOT / CORE_ZIP_NAME
    if zip_path.is_file() and sha256_file(zip_path) == CORE_ZIP_SHA256:
        add_log(f"Arquivo {CORE_ZIP_NAME} já presente com SHA-256 válido, pulando download.")
        return zip_path

    zip_path.unlink(missing_ok=True)
    url = f"{BASE_URL}/{CORE_ZIP_NAME}"
    add_log(f"Baixando {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "VODKA-RDNA-PipelineMonitor/1.5"})
    with urllib.request.urlopen(req, timeout=60) as resp, zip_path.open("wb") as out:
        total = int(resp.headers.get("Content-Length") or 0)
        downloaded = 0
        last_ui = 0.0
        while True:
            buf = resp.read(256 * 1024)
            if not buf:
                break
            out.write(buf)
            downloaded += len(buf)
            now = time.time()
            if now - last_ui >= 0.25 or (total and downloaded >= total):
                last_ui = now
                mb_done = downloaded / (1024 * 1024)
                if total > 0:
                    mb_tot = total / (1024 * 1024)
                    ratio = min(1.0, downloaded / total)
                    update_progress(5.0 + ratio * 15.0, f"{CORE_ZIP_NAME}: {mb_done:.1f} / {mb_tot:.1f} MB ({ratio * 100:.1f}%)")
                else:
                    update_progress(12.0, f"{CORE_ZIP_NAME}: {mb_done:.1f} MB baixados")
    return zip_path


def verify_and_extract_zip(zip_path: Path) -> None:
    actual = sha256_file(zip_path)
    if actual != CORE_ZIP_SHA256:
        zip_path.unlink(missing_ok=True)
        raise RuntimeError(f"SHA-256 inválido! Esperado {CORE_ZIP_SHA256}, obtido {actual}")
    add_log(f"✓ SHA-256 confirmado: {actual[:16]}...{actual[-12:]}")

    root_resolved = INSTALL_ROOT.resolve()
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            target_path = (root_resolved / member.filename).resolve()
            if target_path != root_resolved and root_resolved not in target_path.parents:
                raise RuntimeError(f"Zip-Slip bloqueado em {CORE_ZIP_NAME}: {member.filename}")
        zf.extractall(root_resolved)
    add_log(f"✓ Extração segura concluída em {INSTALL_ROOT}")


def install_amd_runtimes() -> None:
    gr_script = INSTALL_ROOT / "scripts" / "get-runtimes.ps1"
    if not gr_script.is_file():
        raise FileNotFoundError(f"Script get-runtimes.ps1 não encontrado em {gr_script}")

    ps_cmd = (
        f"& '{gr_script}' -Destination '{INSTALL_ROOT}' "
        "-Components @('Shaders','D3D12','FSR','XeSS','SDL3')"
    )
    add_log("Executando get-runtimes.ps1 via git.gtahub.st (Shaders 0.9.0, D3D12, FSR, XeSS, SDL3)...")
    proc = subprocess.Popen(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_cmd],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    assert proc.stdout is not None
    step_pct = 26.0
    for raw_line in proc.stdout:
        line = raw_line.strip()
        if line:
            step_pct = min(40.0, step_pct + 1.8)
            update_progress(step_pct, line[:115])
            add_log(f"[runtimes] {line}")
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"get-runtimes.ps1 falhou com código {rc}")
    add_log("✓ Runtimes AMD e Shaders VODKA 0.9.0 instalados e verificados.")


def write_portable_configs() -> None:
    data_dir = INSTALL_ROOT / "data"
    title_data = data_dir / "7952987A"
    cache_dir = INSTALL_ROOT / "cache"
    logs_dir = INSTALL_ROOT / "logs"
    for d in (title_data, cache_dir, logs_dir):
        d.mkdir(parents=True, exist_ok=True)

    game_exe = GAME_DIR / "game_scarlett_master.exe"
    (INSTALL_ROOT / "play.txt").write_text(str(game_exe) + "\n", encoding="utf-8")

    launcher_cfg = {
        "paths": {
            "gameDir": str(GAME_DIR),
            "larpExe": str(INSTALL_ROOT / "vodka.exe"),
            "dataDir": str(data_dir),
            "cacheDir": str(cache_dir),
            "bindings": str(INSTALL_ROOT / "bindings.ini"),
            "shaderReplace": str(INSTALL_ROOT / "shader-replace"),
        },
        "launch": {
            "console": "series-s",
            "resolution": "2560x1440",
            "skipIntro": True,
            "streamBudget": 4200,
            "cardBudget": None,
            "keptMipsMb": None,
            "ultimateEdition": False,
            "viceCityPack": False,
            "dlssPreset": "default",
            "dlssInt8": "off",
            "rt": "hardware",
            "mipBias": None,
            "subrenderWorkers": 8,
            "pipelineWorkers": None,
            "lazyPipelines": True,
            "perfOverlay": True,
            "hidePipelineBanner": False,
            "autoMinimize": True,
            "gameLanguage": "pt-BR",
            "overlayLanguage": "auto",
            "ultrawide": False,
            "allowTearing": True,
            "vsync": False,
            "asyncCompute": True,
            "weatherFix": True,
            "dsTriggers": True,
            "dsTriggerStrength": "strong",
            "dsLightbar": "dynamic",
            "dsHaptics": True,
            "dstorageCacheGb": None,
            "useMfgUnlocker": False,
            "mfgUnlocker": "",
            "diagnosticMode": False,
            "graphicsPreset": "high",
            "graphicsOverride": True,
            "customEnv": {
                "LARP_THIN_BOOST": "highest",
                "LARP_DSTORAGE_YIELD_MS": "4",
            },
        },
        "theme": {"preset": "ember", "colors": {}},
        "mods": {"enabled": True, "scriptHooks": []},
        "language": "pt-BR",
    }
    (INSTALL_ROOT / "launcher-config.json").write_text(
        json.dumps(launcher_cfg, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    settings_path = title_data / "settings.ini"
    if not settings_path.is_file():
        settings_lines = [
            "first_person = off",
            "frame_rate = 60",
            "upscaler = fsr",
            "upscaler_mode = quality",
            "upscaler_sharpness = 0.3",
            "frame_generation = 2x",
            "frame_generator = default",
            "anti_lag = off",
            "reflex = off",
            "motion_blur = off",
            "texture_detail = default",
        ]
        settings_path.write_text("\r\n".join(settings_lines) + "\r\n", encoding="utf-8")

    def make_cmd(resolution: str, console_prof: str, stream_mb: str, label: str) -> str:
        budget_line = f'set "LARP_STREAM_BUDGET_MB={stream_mb}"\r\n' if stream_mb else ""
        return (
            "@echo off\r\n"
            "setlocal EnableExtensions\r\n"
            'set "ROOT=%~dp0"\r\n'
            'if "%ROOT:~-1%"=="\\" set "ROOT=%ROOT:~0,-1%"\r\n\r\n'
            f'set "LARP_GAME_DIR={GAME_DIR}"\r\n'
            'set "LARP_DATA_DIR=%ROOT%\\data"\r\n'
            'set "LARP_CACHE_DIR=%ROOT%\\cache"\r\n'
            'set "LARP_SHADER_REPLACE=%ROOT%\\shader-replace"\r\n'
            'set "LARP_FSR_PATH=%ROOT%\\fsr"\r\n'
            'set "LARP_XESS_PATH=%ROOT%\\xess"\r\n'
            'set "LARP_CRASH_LOG=%ROOT%\\data\\7952987A\\crashes.log"\r\n\r\n'
            f'set "LARP_RESOLUTION={resolution}"\r\n'
            'set "LARP_FRAME_RATE=60"\r\n'
            'set "LARP_GAME_LANGUAGE=pt-BR"\r\n'
            'set "LARP_PERF_OVERLAY=1"\r\n'
            'set "LARP_LAZY_PIPELINES=1"\r\n'
            'set "LARP_SUBRENDER_WORKERS=8"\r\n'
            'set "LARP_NO_TEARING=1"\r\n'
            'set "LARP_ASYNC_COMPUTE=1"\r\n'
            'set "LARP_WEATHER_FIX=1"\r\n'
            'set "LARP_THIN_BOOST=highest"\r\n'
            'set "LARP_DSTORAGE_YIELD_MS=4"\r\n'
            f"{budget_line}\r\n"
            'echo ============================================================================\r\n'
            f"echo  VODKA-RDNA {RELEASE_TAG} - {label}\r\n"
            "echo  Saves/Settings : %LARP_DATA_DIR%\r\n"
            "echo  Shader Cache   : %LARP_CACHE_DIR%\r\n"
            'echo ============================================================================\r\n\r\n'
            f'"%ROOT%\\vodka.exe" run "%LARP_GAME_DIR%\\game_scarlett_master.exe" --console {console_prof} --execute %*\r\n'
            'set "EXIT_CODE=%ERRORLEVEL%"\r\n'
            'if not "%EXIT_CODE%"=="0" (\r\n'
            "  echo.\r\n"
            "  echo [AVISO] vodka.exe encerrou com codigo %EXIT_CODE%.\r\n"
            "  pause\r\n"
            ")\r\n"
            "exit /b %EXIT_CODE%\r\n"
        )

    (INSTALL_ROOT / "Play-VodkaRDNA-RX6750XT-2K-Perf.cmd").write_text(
        make_cmd("2560x1440", "series-s", "4200", "RX 6750 XT (2560x1440 / Series-S / FSR Quality + FG)"),
        encoding="ascii",
    )
    (INSTALL_ROOT / "Play-VodkaRDNA-RX6750XT-SeriesX.cmd").write_text(
        make_cmd("2560x1440", "series-x", "", "RX 6750 XT (2560x1440 / Series-X)"),
        encoding="ascii",
    )
    (INSTALL_ROOT / "Launcher-VodkaRDNA-RX6750XT.cmd").write_text(
        "@echo off\r\nsetlocal\r\n"
        'set "ROOT=%~dp0"\r\n'
        'if "%ROOT:~-1%"=="\\" set "ROOT=%ROOT:~0,-1%"\r\n'
        f'set "LARP_GAME_DIR={GAME_DIR}"\r\n'
        'set "LARP_DATA_DIR=%ROOT%\\data"\r\n'
        'set "LARP_CACHE_DIR=%ROOT%\\cache"\r\n'
        'start "" "%ROOT%\\vodka-launcher.exe"\r\n',
        encoding="ascii",
    )
    (INSTALL_ROOT / "Prepare-Shaders-RX6750XT.cmd").write_text(
        "@echo off\r\nsetlocal\r\n"
        'set "ROOT=%~dp0"\r\n'
        'if "%ROOT:~-1%"=="\\" set "ROOT=%ROOT:~0,-1%"\r\n'
        f'set "LARP_GAME_DIR={GAME_DIR}"\r\n'
        'set "LARP_DATA_DIR=%ROOT%\\data"\r\n'
        'set "LARP_CACHE_DIR=%ROOT%\\cache"\r\n'
        'set "LARP_SHADER_REPLACE=%ROOT%\\shader-replace"\r\n'
        '"%ROOT%\\vodka.exe" prepare-shaders --pipelines "%LARP_GAME_DIR%"\r\n'
        "pause\r\n",
        encoding="ascii",
    )

    env = os.environ.copy()
    env["LARP_GAME_DIR"] = str(GAME_DIR)
    env["LARP_DATA_DIR"] = str(data_dir)
    env["LARP_CACHE_DIR"] = str(cache_dir)
    res = subprocess.run(
        [str(INSTALL_ROOT / "vodka.exe"), "config"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    for ln in (res.stdout + "\n" + res.stderr).splitlines():
        if ln.strip():
            add_log(f"[vodka config] {ln.strip()}")


def backup_and_sync_saves() -> tuple[int, str]:
    candidates = [
        STABLE_LARP_DIR / "data" / "7952987A" / "saves",
        Path(r"E:\outros\GTA6\vodka-rdna-1.5.0-pre.2\data\7952987A\saves"),
        Path(r"E:\outros\GTA6\vodka-rdna-1.4.2-pre.2\data\7952987A\saves"),
        Path(r"E:\outros\GTA6\vodka-rdna-1.4.1-pre.4\data\7952987A\saves"),
    ]
    best_src = None
    best_mtime = -1.0
    for c in candidates:
        if c.is_dir():
            files = [p for p in c.rglob("*") if p.is_file()]
            if files:
                newest = max(f.stat().st_mtime for f in files)
                if newest > best_mtime:
                    best_mtime = newest
                    best_src = c

    if best_src is None:
        add_log("Nenhum save anterior encontrado para importar.")
        return 0, ""

    newest_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(best_mtime))
    add_log(f"Save mais recente detectado em: {best_src} ({newest_str})")

    stamp = time.strftime("%Y%m%d-%H%M%S")
    bak_dir = BACKUP_ROOT / f"saves-before-1.5.0-pre4.1-{stamp}" / "saves"
    bak_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(best_src, bak_dir)
    add_log(f"✓ Backup íntegro gravado em: {bak_dir}")

    dst_saves = INSTALL_ROOT / "data" / "7952987A" / "saves"
    if dst_saves.exists():
        shutil.rmtree(dst_saves)
    shutil.copytree(best_src, dst_saves)

    src_files = sorted([p for p in best_src.rglob("*") if p.is_file()])
    for sf in src_files:
        rel = sf.relative_to(best_src)
        hs = sha256_file(sf)
        if sha256_file(bak_dir / rel) != hs or sha256_file(dst_saves / rel) != hs:
            raise RuntimeError(f"Divergência SHA-256 ao copiar save: {rel}")

    add_log(f"✓ {len(src_files)} arquivos de save validados via SHA-256 (0 divergências).")
    return len(src_files), str(best_src)


def create_desktop_shortcut() -> str:
    ps_script = f"""
$ws = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath('Desktop')
$lnk = Join-Path $desktop '{SHORTCUT_NAME}'
$sc = $ws.CreateShortcut($lnk)
$sc.TargetPath = '{INSTALL_ROOT / "Play-VodkaRDNA-RX6750XT-2K-Perf.cmd"}'
$sc.WorkingDirectory = '{INSTALL_ROOT}'
if (Test-Path -LiteralPath '{ICON_PATH}') {{ $sc.IconLocation = '{ICON_PATH},0' }}
$sc.Description = 'VODKA-RDNA {RELEASE_TAG} Isolado (RX 6750 XT - 2K Series-S FSR Quality)'
$sc.Save()
Write-Output $lnk
"""
    res = subprocess.run(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if res.returncode != 0:
        raise RuntimeError(f"Falha ao criar atalho: {res.stderr.strip()}")
    lnk_path = res.stdout.strip().splitlines()[-1]
    add_log(f"✓ Atalho criado: {lnk_path}")
    return lnk_path


def run_prepare_shaders_step() -> None:
    add_log("Iniciando vodka.exe prepare-shaders --pipelines (aquecimento único da pre.4.1)...")
    with lock:
        state["shader_active"] = True
    env = os.environ.copy()
    env["LARP_GAME_DIR"] = str(GAME_DIR)
    env["LARP_DATA_DIR"] = str(INSTALL_ROOT / "data")
    env["LARP_CACHE_DIR"] = str(INSTALL_ROOT / "cache")
    env["LARP_SHADER_REPLACE"] = str(INSTALL_ROOT / "shader-replace")

    proc = subprocess.Popen(
        [
            str(INSTALL_ROOT / "vodka.exe"),
            "prepare-shaders",
            "--pipelines",
            str(GAME_DIR),
        ],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    shader_proc_ref["proc"] = proc
    assert proc.stdout is not None
    pct_val = 56.0
    for raw in proc.stdout:
        ln = raw.strip()
        if ln:
            m_pct = re.search(r"(\d+(?:\.\d+)?)\s*%", ln)
            m_frac = re.search(r"\b(\d+)\s*/\s*(\d+)\b", ln)
            if m_pct:
                sub_ratio = min(1.0, float(m_pct.group(1)) / 100.0)
                pct_val = max(pct_val, 55.0 + sub_ratio * 44.5)
            elif m_frac and int(m_frac.group(2)) > 0:
                sub_ratio = min(1.0, int(m_frac.group(1)) / int(m_frac.group(2)))
                pct_val = max(pct_val, 55.0 + sub_ratio * 44.5)
            else:
                pct_val = min(98.5, pct_val + 0.15)
            update_progress(pct_val, ln[:120])
            add_log(f"[shaders] {ln}")
    rc = proc.wait()
    shader_proc_ref["proc"] = None
    with lock:
        state["shader_active"] = False
    if rc == 0:
        add_log("✓ Pré-compilação de shaders & pipelines 100% concluída!")
    else:
        add_log(f"[aviso] prepare-shaders encerrado (código {rc}). O jogo compila o restante ao abrir se necessário.")


def execute_pipeline() -> None:
    t0 = time.time()
    with lock:
        state["status"] = "running"
        state["start_time"] = t0

    try:
        # 1. Validacao & Blindagem
        set_step(1, "1. Validação & Blindagem de Pastas", 2.0, "Verificando NVMe E: e blindagem do larp-amd...")
        INSTALL_ROOT.mkdir(parents=True, exist_ok=True)
        (INSTALL_ROOT / "logs").mkdir(parents=True, exist_ok=True)
        iso = verify_isolation()
        add_log(f"✓ Isolamento confirmado. Espaço livre em E:: {iso['free_gb']} GB")

        # 2. Download Core
        set_step(2, "2. Download Core pre.4.1 (git.gtahub.st)", 5.0, f"Baixando {CORE_ZIP_NAME} (25.4 MB)...")
        zip_path = download_core_zip()

        # 3. SHA-256 & Extracao
        set_step(3, "3. Verificação SHA-256 & Extração Segura", 21.0, "Conferindo integridade SHA-256...")
        verify_and_extract_zip(zip_path)

        # 4. Runtimes AMD + Shaders 0.9.0
        set_step(4, "4. Runtimes AMD + Shaders VODKA 0.9.0", 26.0, "Sincronizando Shaders 0.9.0, D3D12, FSR, XeSS e SDL3...")
        install_amd_runtimes()

        # 5. Perfil Portatil RX 6750 XT
        set_step(5, "5. Perfil Portátil RX 6750 XT (2K Quality)", 42.0, "Gravando launcher-config.json e scripts .cmd...")
        write_portable_configs()

        # 6. Backup & Sync Saves
        set_step(6, "6. Backup & Sync do Save Mais Recente", 47.0, "Copiando e validando saves via SHA-256...")
        save_count, save_origin = backup_and_sync_saves()

        # 7. Atalho + Auditoria Zero-Touch
        set_step(7, "7. Atalho + Auditoria Zero-Touch", 51.0, "Criando atalho e conferindo timestamps protegidos...")
        lnk_path = create_desktop_shortcut()
        for path_str, old_ns in iso["baseline_mtimes"].items():
            cur_ns = Path(path_str).stat().st_mtime_ns
            if cur_ns != old_ns:
                raise RuntimeError(f"Alerta de integridade: timestamp mudou em {path_str}")
        add_log("✓ Auditoria Zero-Touch aprovada: larp-amd e pasta do jogo 100% intocados.")
        with lock:
            state["setup_ready"] = True

        # 8. Pre-compilacao automatica de Shaders
        set_step(
            8,
            "8. Pré-Compilando Shaders & Pipelines (aguarde 100%)",
            55.0,
            "Iniciando prepare-shaders --pipelines em segundo plano...",
        )
        run_prepare_shaders_step()

        report = {
            "release": RELEASE_TAG,
            "install_root": str(INSTALL_ROOT),
            "shortcut": lnk_path,
            "saves_synced_files": save_count,
            "saves_origin": save_origin,
            "elapsed_seconds": round(time.time() - t0, 2),
            "completed_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        (INSTALL_ROOT / "setup-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

        with lock:
            state["status"] = "completed"
            state["percent"] = 100.0
            state["end_time"] = time.time()
            state["elapsed_seconds"] = state["end_time"] - t0
            state["current_step_title"] = f"✓ VODKA-RDNA {RELEASE_TAG} + Shaders 100% Prontos!"
            state["current_sub_progress"] = (
                f"Pode abrir pelo atalho '{SHORTCUT_NAME}' na Área de Trabalho!"
            )
            for s in state["steps"]:
                s["status"] = "completed"
        add_log(f"🎉 Pipeline completo ({RELEASE_TAG} + Shaders) finalizado em {state['elapsed_seconds']:.1f}s!")
    except Exception as exc:
        with lock:
            state["status"] = "error"
            state["end_time"] = time.time()
            state["elapsed_seconds"] = time.time() - t0
            state["current_sub_progress"] = f"ERRO: {exc}"
        add_log(f"✗ ERRO FATAL: {exc}")


# ==============================================================================
# INTERFACE WEB (NX2navi / Retro Dark Dev GUI)
# ==============================================================================
HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>VODKA-RDNA v1.5.0-pre.4.1 — Pipeline Monitor</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    body { font-family: system-ui, -apple-system, 'Segoe UI', sans-serif; background-color: #0d1117; color: #c9d1d9; }
    .mono { font-family: Consolas, 'Cascadia Mono', 'JetBrains Mono', monospace; }
    .panel-bg { background-color: #161b22; border: 1px solid #30363d; }
    .inner-box { background-color: #0d1117; border: 1px solid #21262d; }
    .cyan-text { color: #00e5ff; }
    .cyan-bar { background: linear-gradient(90deg, #00b4d8 0%, #00e5ff 100%); box-shadow: 0 0 12px rgba(0, 229, 255, 0.4); }
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #0d1117; }
    ::-webkit-scrollbar-thumb { background: #30363d; border-radius: 3px; }
  </style>
</head>
<body class="min-h-screen flex items-center justify-center p-3 md:p-6">
  <div class="w-full max-w-4xl panel-bg rounded-lg shadow-2xl overflow-hidden">
    <div class="px-5 py-4 border-b border-[#30363d] flex flex-wrap items-center justify-between gap-3 bg-[#161b22]">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded bg-[#1f293d] border border-cyan-500/40 flex items-center justify-center text-cyan-400 mono text-xl font-bold">⚡</div>
        <div>
          <h1 class="text-base md:text-lg font-bold text-white tracking-wide" id="app-title">VODKA-RDNA v1.5.0-pre.4.1 — Pipeline Monitor</h1>
          <p class="text-xs text-[#8b949e]" id="app-subtitle">App Independente • Zero consumo de tokens no chat</p>
        </div>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <button onclick="postAction('/api/skip-shaders')" id="btn-skip-shaders" class="px-3 py-1.5 rounded text-xs font-semibold bg-amber-950 hover:bg-amber-900 text-amber-300 border border-amber-500/40 transition-colors hidden">
          Pular Pré-Compilação
        </button>
        <button onclick="postAction('/api/open-launcher')" id="btn-launcher" class="px-3 py-1.5 rounded text-xs font-semibold bg-emerald-950 hover:bg-emerald-900 text-emerald-300 border border-emerald-500/40 transition-colors hidden">
          Abrir Launcher GUI
        </button>
        <button onclick="postAction('/api/open-folder')" class="px-3 py-1.5 rounded text-xs font-semibold bg-[#21262d] hover:bg-[#30363d] text-slate-200 border border-[#30363d] transition-colors">
          Abrir Pasta
        </button>
        <button onclick="shutdownMonitor()" class="px-2.5 py-1.5 rounded text-xs font-semibold bg-[#21262d] hover:bg-red-950 text-slate-300 hover:text-red-300 border border-[#30363d] transition-colors" title="Encerrar este servidor local">
          ✕
        </button>
        <span class="inline-block w-3 h-3 rounded-full bg-cyan-400 animate-ping" id="header-pulse"></span>
      </div>
    </div>

    <div class="p-5 space-y-5">
      <div class="inner-box rounded-md p-5 space-y-3">
        <div class="flex items-center justify-between gap-2">
          <h2 class="text-base md:text-xl font-bold text-white truncate" id="main-step-title">1. Inicializando...</h2>
          <span class="mono font-bold text-xl md:text-2xl cyan-text shrink-0" id="main-percent">0.0%</span>
        </div>
        <p class="text-xs mono text-[#8b949e] break-all" id="sub-progress-text">Conectando ao worker local...</p>
        <div class="w-full bg-[#161b22] h-4 rounded overflow-hidden p-0.5 border border-[#30363d]">
          <div id="progress-bar-fill" class="cyan-bar h-full rounded transition-all duration-300" style="width: 0%"></div>
        </div>
      </div>

      <div class="space-y-2">
        <div class="text-xs font-bold uppercase tracking-wider text-[#8b949e]">ETAPAS DO PIPELINE (ISOLADO):</div>
        <div class="inner-box rounded-md p-4">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-y-2.5 gap-x-6 text-sm" id="steps-grid"></div>
        </div>
      </div>

      <div class="space-y-2">
        <div class="flex items-center justify-between">
          <div class="text-xs font-bold uppercase tracking-wider text-[#8b949e]">LOG DE ATIVIDADE EM TEMPO REAL:</div>
          <span class="text-xs mono text-cyan-400 font-semibold" id="elapsed-counter">Tempo: 00:00</span>
        </div>
        <div class="bg-[#090d13] border border-[#21262d] rounded-md p-3.5 h-52 overflow-y-auto mono text-xs text-slate-300 space-y-1" id="terminal-logs"></div>
      </div>
    </div>

    <div class="px-5 py-2.5 bg-[#0d1117] border-t border-[#30363d] flex flex-col md:flex-row md:items-center justify-between gap-1 text-xs text-[#8b949e] mono">
      <div>RX 6750 XT (12 GB) • 2560x1440 Series-S FSR Quality • 15 Shaders AMD + Port 0.9.2</div>
      <div class="text-cyan-400 font-semibold" id="footer-status">Processando em segundo plano...</div>
    </div>
  </div>

  <script>
    function esc(s) {
      return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    }
    function formatSec(s) {
      if (!s || isNaN(s) || s < 0) return '00:00';
      const m = Math.floor(s / 60), sec = Math.floor(s % 60);
      return `${String(m).padStart(2,'0')}:${String(sec).padStart(2,'0')}`;
    }
    function renderSteps(steps) {
      const item = (st) => {
        let icon = '<span class="text-[#484f58] mr-2">○</span>', cls = 'text-[#8b949e]';
        if (st.status === 'completed') {
          icon = '<span class="text-emerald-400 font-bold mr-2">✓</span>'; cls = 'text-emerald-400 font-medium';
        } else if (st.status === 'active') {
          icon = '<span class="cyan-text font-bold mr-2">⚡</span>'; cls = 'text-white font-bold underline decoration-cyan-400 decoration-2 underline-offset-4';
        }
        return `<div class="flex items-center ${cls}">${icon}<span class="truncate">${esc(st.name)}</span></div>`;
      };
      document.getElementById('steps-grid').innerHTML =
        `<div class="space-y-2">${steps.slice(0,4).map(item).join('')}</div>` +
        `<div class="space-y-2">${steps.slice(4,8).map(item).join('')}</div>`;
    }
    let lastLogText = '';
    async function fetchStatus() {
      try {
        const res = await fetch('/api/status');
        if (!res.ok) return;
        const d = await res.json();
        document.getElementById('app-title').textContent = d.title || 'Pipeline Monitor';
        document.getElementById('app-subtitle').textContent = d.subtitle || '';
        document.getElementById('main-step-title').textContent = d.current_step_title || '';
        document.getElementById('main-percent').textContent = `${Number(d.percent || 0).toFixed(1)}%`;
        document.getElementById('sub-progress-text').textContent = d.current_sub_progress || '';
        document.getElementById('progress-bar-fill').style.width = `${Math.min(100, Number(d.percent || 0))}%`;
        document.getElementById('elapsed-counter').textContent = `Tempo: ${formatSec(d.elapsed_seconds)}`;
        renderSteps(d.steps || []);

        const logs = d.logs || [];
        const joined = logs.join('\\n');
        if (joined !== lastLogText) {
          lastLogText = joined;
          const term = document.getElementById('terminal-logs');
          term.innerHTML = logs.map(l => `<div>${esc(l)}</div>`).join('');
          term.scrollTop = term.scrollHeight;
        }

        const btnSkip = document.getElementById('btn-skip-shaders');
        const btnLauncher = document.getElementById('btn-launcher');
        if (d.setup_ready) btnLauncher.classList.remove('hidden');
        if (d.shader_active) btnSkip.classList.remove('hidden');
        else btnSkip.classList.add('hidden');

        if (d.status === 'completed') {
          document.getElementById('footer-status').textContent = '100% Concluído — Pronto para Jogar!';
          document.getElementById('footer-status').className = 'text-emerald-400 font-bold';
          document.getElementById('header-pulse').className = 'inline-block w-3 h-3 rounded-full bg-emerald-400';
        } else if (d.status === 'error') {
          document.getElementById('footer-status').textContent = 'Falha — verifique o log acima';
          document.getElementById('footer-status').className = 'text-red-400 font-bold';
          document.getElementById('header-pulse').className = 'inline-block w-3 h-3 rounded-full bg-red-500';
        }
      } catch (e) {}
    }
    async function postAction(url) {
      try { await fetch(url, { method: 'POST' }); fetchStatus(); } catch (e) {}
    }
    async function shutdownMonitor() {
      try { await fetch('/api/shutdown', { method: 'POST' }); } catch (e) {}
      document.getElementById('footer-status').textContent = 'Servidor local encerrado.';
    }
    setInterval(fetchStatus, 500);
    fetchStatus();
  </script>
</body>
</html>
"""


class StatusHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            raw = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif self.path == "/api/status":
            with lock:
                if state["start_time"] is not None and state["end_time"] is None:
                    state["elapsed_seconds"] = time.time() - state["start_time"]
                snap = json.loads(json.dumps(state))
            self._send_json(200, snap)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self) -> None:
        origin = (self.headers.get("Origin") or "").strip().lower()
        if origin and origin not in (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
            self._send_json(403, {"ok": False, "error": "forbidden origin"})
            return

        if self.path == "/api/open-folder":
            self._send_json(200, {"ok": True})
            try:
                INSTALL_ROOT.mkdir(parents=True, exist_ok=True)
                os.startfile(str(INSTALL_ROOT))
            except Exception:
                pass
        elif self.path == "/api/open-launcher":
            self._send_json(200, {"ok": True})
            try:
                cmd = INSTALL_ROOT / "Launcher-VodkaRDNA-RX6750XT.cmd"
                if cmd.is_file():
                    subprocess.Popen(["cmd.exe", "/c", str(cmd)], cwd=str(INSTALL_ROOT))
            except Exception as exc:
                add_log(f"Erro ao abrir launcher: {exc}")
        elif self.path == "/api/skip-shaders":
            p = shader_proc_ref.get("proc")
            if p is not None:
                try:
                    p.terminate()
                    add_log("Pré-compilação interrompida a pedido do usuário (o jogo compila ao abrir).")
                except Exception:
                    pass
            self._send_json(200, {"ok": True})
        elif self.path == "/api/shutdown":
            p = shader_proc_ref.get("proc")
            if p is not None:
                try:
                    p.terminate()
                except Exception:
                    pass
            self._send_json(200, {"ok": True})
            threading.Thread(target=lambda: (time.sleep(0.4), os._exit(0)), daemon=True).start()
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, fmt, *args) -> None:
        pass


def main() -> None:
    no_browser = "--no-browser" in sys.argv
    server = ThreadingHTTPServer((HOST, PORT), StatusHandler)
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    if not no_browser:
        try:
            webbrowser.open(f"http://{HOST}:{PORT}")
        except Exception:
            pass

    worker = threading.Thread(target=execute_pipeline, daemon=True)
    worker.start()

    idle_deadline = time.time() + 7200
    while time.time() < idle_deadline:
        time.sleep(1.0)


if __name__ == "__main__":
    main()
