@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Isolated test profile for AMD Radeon RX 6750 XT (RDNA 2, 12 GB VRAM) on Windows.
rem Uses separate cache and log directories so it does not interfere with Play-VIctory-AMD.cmd.
rem The title's folder: VICTORY_GAME_DIR, else game_dir in victory.toml.
set "_cfg_game_dir="
if not defined VICTORY_GAME_DIR if exist "%~dp0victory.toml" (
  for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%~dp0victory.toml") do (
    for /f "tokens=1" %%K in ("%%A") do if /i "%%K"=="game_dir" (
      for /f "tokens=* delims= " %%V in ("%%B") do set "_cfg_game_dir=%%~V"
    )
  )
)
if defined _cfg_game_dir set "VICTORY_GAME_DIR=%_cfg_game_dir:'=%"
if not defined VICTORY_GAME_DIR set "VICTORY_GAME_DIR=E:\outros\GTA6\GTA6.Xbox.v1.0.2.1-CYBERLEEK"
if not defined VICTORY_GAME_DIR (
  echo Set VICTORY_GAME_DIR or game_dir in victory.toml to the folder containing your title executable. 1>&2
  pause
  exit /b 2
)
if not exist "%VICTORY_GAME_DIR%\game_scarlett_master.exe" (
  echo game_scarlett_master.exe not found in VICTORY_GAME_DIR: "%VICTORY_GAME_DIR%" 1>&2
  pause
  exit /b 2
)
set "runner=%~dp0victory-3d-rtx-pareto-residency.exe"
if not exist "%runner%" set "runner=%~dp0target\release\victory.exe"
if not exist "%runner%" (
  echo Extract the Windows release or run cargo build --release --locked -p victory. 1>&2
  pause
  exit /b 2
)

rem Isolated cache & logs for RX 6750 XT testing
if not defined VICTORY_CACHE_DIR set "VICTORY_CACHE_DIR=%LOCALAPPDATA%\VIctory\cache-rx6750xt-test"
if not defined VICTORY_LOG_FILE if not defined VICTORY_LOG_DIR set "VICTORY_LOG_DIR=%~dp0logs\rx6750xt-test"

if not defined VICTORY_AMBIENT_AIR set "VICTORY_AMBIENT_AIR=1.5"
if not defined VICTORY_TEXTURE_NO_WAIT set "VICTORY_TEXTURE_NO_WAIT=1"
if not defined VICTORY_WIDE_BACK set "VICTORY_WIDE_BACK=1"
if not defined VICTORY_CARD_REHASH_RUNS set "VICTORY_CARD_REHASH_RUNS=1"
if not defined VICTORY_JOIN_COPIES set "VICTORY_JOIN_COPIES=1"
if not defined VICTORY_INDIRECT_WINDOW set "VICTORY_INDIRECT_WINDOW=1"
if not defined VICTORY_RELAY_COPY set "VICTORY_RELAY_COPY=1"
if not defined VICTORY_CARD_STEPS set "VICTORY_CARD_STEPS=2"
if not defined VICTORY_INDIRECT_BATCH set "VICTORY_INDIRECT_BATCH=2"
if not defined VICTORY_MAP_THREADS set "VICTORY_MAP_THREADS=1"
if not defined VICTORY_CARD_AWAKE set "VICTORY_CARD_AWAKE=1"
if not defined VICTORY_SHOW_AFTER set "VICTORY_SHOW_AFTER=1"
if not defined VICTORY_AMBIENT set "VICTORY_AMBIENT=constant:0.8"
if not defined VICTORY_TEXTURE_GUARD set "VICTORY_TEXTURE_GUARD=0"

rem Async paths: THIN and JOIN_PARTS tested stable on AMD.
if not defined VICTORY_THIN set "VICTORY_THIN=1"
if not defined VICTORY_JOIN_PARTS set "VICTORY_JOIN_PARTS=8"
if not defined VICTORY_UPLOAD_AHEAD set "VICTORY_UPLOAD_AHEAD=1"

rem Renderer ports 5, 6 and 7 on; Port 1 off for AMD.
if not defined VICTORY_PORT_CONSTANTS set "VICTORY_PORT_CONSTANTS=0"
if not defined VICTORY_PORT_CBV set "VICTORY_PORT_CBV=1"
if not defined VICTORY_PORT_GUARD set "VICTORY_PORT_GUARD=1"
if not defined VICTORY_PORT_JOURNAL set "VICTORY_PORT_JOURNAL=1"

rem Megafork / RDNA 2 (12 GB VRAM) tuning flags
if not defined VICTORY_LATE_WAIT set "VICTORY_LATE_WAIT=3"
if not defined VICTORY_TEXTURE_BATCH set "VICTORY_TEXTURE_BATCH=1"
if not defined VICTORY_GROUPED_MESH_CLAMP set "VICTORY_GROUPED_MESH_CLAMP=1"
if not defined VICTORY_MESH_DRAW_BUDGET set "VICTORY_MESH_DRAW_BUDGET=4096"
if not defined VICTORY_MESH_POOL_MB set "VICTORY_MESH_POOL_MB=1024"
if not defined VICTORY_FPS_OVERLAY set "VICTORY_FPS_OVERLAY=0"

if not defined VICTORY_LIBRARY_STORE_LATER set "VICTORY_LIBRARY_STORE_LATER=1"
if not defined VICTORY_PIPELINE_WAIT_MS set "VICTORY_PIPELINE_WAIT_MS=0"
if not defined VICTORY_LEVELS_ON_DEMAND set "VICTORY_LEVELS_ON_DEMAND=1"
if not defined VICTORY_CARD_BUFFERS_MIN_KB set "VICTORY_CARD_BUFFERS_MIN_KB=64"
if not defined VICTORY_POKE set "VICTORY_POKE=b99f876b74d4a77f@71b6330:1"
if not defined VICTORY_LOG if not defined RUST_LOG set "VICTORY_LOG=warn"

"%runner%" run "%VICTORY_GAME_DIR%\game_scarlett_master.exe" --console series-x --execute
exit /b %errorlevel%
