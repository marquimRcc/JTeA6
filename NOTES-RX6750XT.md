# VIctory-xmem — Notas de Tuning RX 6750 XT 12GB (RDNA 2 / Wayland)

**Branch:** `victory-rx6750xt-tuning` (base: `bc754df`)  
**Hardware:** AMD Radeon RX 6750 XT 12 GB (`0x73df`, RDNA 2 / `GFX10.3`), Core i5-12400F (6C/12T), 32 GB RAM, 2560x1440 @ 144 Hz (KDE Plasma Wayland).

## Configuração Validada (19/12/2026)

Comando aprovado:
```bash
/home/marcos/GTA6/VIctory-xmem/play.sh VICTORY_FSR=0 VICTORY_XESS=quality
```
*(Já salvo como padrão em `run.conf` — basta rodar `/home/marcos/GTA6/VIctory-xmem/play.sh`)*

### O que resolveu os problemas iniciais
1. **FPS travado em ~30 FPS:**
   - Substituído FSR 4 FP8 emulado via FP16 (lento em RDNA 2) por **Intel XeSS 3.0.2 (`DP4a` / INT8 nativo)** em `quality` + **AMD Frame Generation 3.1.6 Direct (`VICTORY_FIDELITYFX_FRAMEGEN=1`, `VICTORY_FIDELITYFX_FRAMEGEN_DIRECT=1`, `VICTORY_UI_PLANE=3840x2160`)**.
   - `VICTORY_FRAME_INTERVAL_MS=0` removeu a trava de 30 FPS do console.
   - `VICTORY_CROSS_QUEUE_JOIN=0` corrigiu o gargalo de submissão em CPU 6-core (i5-12400F).
   - `play.sh` sobe o governador da CPU para `performance` via `cpugovctl` durante o jogo.
2. **Qualidade visual & sombras estranhas ao entrar em ambientes:**
   - `VICTORY_BVH_BUILDER=1` + `VICTORY_HW_RT=1` reativou o Ray Tracing DXR 1.1 (antes desligado pelo `VICTORY_PRESET=medium`), eliminando o atraso de 250 ms do substituto `ambient` em locais escuros.
   - `VICTORY_MIP_DROP=0`, sombras `1536px` (`3 cascades`), volumétricos/árvores/folhagem no tier `3`.
3. **Wayland nativo + MangoHud:**
   - `GE-Proton11-19` (`winewayland.drv=b`) com `VICTORY_WAYLAND=1` e `VICTORY_PRESENT_MODE=mailbox`.
   - `play.sh` ativa `MANGOHUD=1` com o perfil do RegataOS (`~/.config/regataos-gcs/MangoHud.conf`).

## Teste Ultra Visual (19/12/2026) — Gargalo de VRAM/GPU
Comando testado:
```bash
/home/marcos/GTA6/VIctory-xmem/play.sh VICTORY_XESS=ultra-quality VICTORY_LOD_SCALE=1.0 VICTORY_SMALL_CULL=1.0 VICTORY_WORLD_DIST_SCALE=1.0 VICTORY_LOW_SHADOWS=2048
```
- **Resultado:** `17.9 FPS` base (`55.7 ms`) / `34 FPS` no MangoHud (FG 2×), `GPU 93–98%` (`51.9 ms`), **VRAM `10.9 / 11.0 GB (99%)`** (`Tex 1.8G`, `RT 2.4G`).
- **Conclusão:** `XeSS ultra-quality` (`1968x1106`) + sombras `2048px` + `LOD 1.0` com `HWRT` ativo satura a VRAM de 12 GB e limita a GPU.

## Testes Adicionais (19/12/2026) — Descartados
1. **Redução de sombras/volumétricos com HWRT (`VICTORY_XESS=quality VICTORY_LOW_SHADOWS=1280 VICTORY_SHADOW_CASCADES=2 VICTORY_VOLUMETRIC_QUALITY=2`):**
   - **Resultado:** Não fez diferença perceptível de FPS.
2. **Desligando Ray Tracing (`VICTORY_BVH_BUILDER=0 VICTORY_XESS=quality`):**
   - **Resultado:** Qualidade de imagem não ficou boa (perda visual sem RT).
