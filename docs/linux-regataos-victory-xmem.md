# Setup Linux (RegataOS 26) — `lobomfz/VIctory-xmem` na RX 6750 XT

**Data:** 2026-12-15 | **Branch:** `feat/linux-regataos-victory-xmem`

## 1. Ambiente validado
- **OS:** Regata OS 26 Temerário (`x11`)
- **Kernel:** `7.0.10-lp160.20-default`
- **GPU / Driver:** AMD Radeon RX 6750 XT 12 GB (RDNA 2 / NAVI22) — **Mesa `26.1.3` (RADV)**, Vulkan `1.4.348`
- **CPU / RAM:** Intel Core i5-12400F (6C/12T) + 32 GB DDR4
- **Proton:** `UMU-Proton-11.0-2e-x86_64` (`~/.local/share/Steam/compatibilitytools.d/UMU-Proton-11.0-2e-x86_64`)

## 2. Separação de armazenamento (NTFS vs. ext4)
- **Dump do jogo (somente leitura no NVMe NTFS `JogosWin`):**
  `/run/media/marcos/JogosWin/outros/GTA6/GTA6.Xbox.v1.0.2.1-CYBERLEEK`
- **Runtime, prefixo Wine/Proton, cache e saves (NVMe `ext4` nativo):**
  `/home/marcos/GTA6/VIctory-xmem`
  - Evita problemas de caracteres `:`, symlinks, permissões POSIX e corrupção de cache de shaders do Proton em NTFS.

## 3. Dependências instaladas via `zypper`
Script reproduzível em [`scripts/linux/install-deps-regataos.sh`](../scripts/linux/install-deps-regataos.sh):
```bash
sudo zypper install -y \
  glslang-devel clang lld llvm \
  mingw64-cross-gcc mingw64-cross-gcc-c++ \
  flex bison wine wine-devel \
  libdrm-devel libxshmfence-devel wayland-protocols-devel
```

## 4. Instalação, build e migração de saves
1. **Backup e migração dos saves do Windows (`larp-amd`):**
   - Origem: `/run/media/marcos/JogosWin/outros/GTA6/larp-amd/data/7952987A/saves/`
   - Backup: `/home/marcos/GTA6/saves-backup-windows/`
   - Destino Linux (`VIctory-xmem`): `/home/marcos/GTA6/VIctory-xmem/local/data/7952987A/saves/` (validado em jogo com todos os slots `SARC0000`–`SARC0015`).
2. **Instalador GUI:** [`scripts/linux/setup-victory-xmem-gui.py`](../scripts/linux/setup-victory-xmem-gui.py) (clona `lobomfz/VIctory-xmem`, instala `Xmemlauncher` via Flatpak `--user` e faz backup/migração de saves).
3. **Pipeline de build e aquecimento concluído:**
   ```bash
   cd /home/marcos/GTA6/VIctory-xmem
   ./setup.sh && ./setup.sh prefix && ./setup.sh fsr4 && ./build.sh build && ./run.sh shaders && ./run.sh warm
   ```
   - Compilados com sucesso: Mesa `26.3.1` patcheado (RADV), `vkd3d-proton`, `victory.exe`, `1421/1421` early native pipelines aquecidos em `151 s` (`0` erros/skips).

## 5. Tuning inicial (`run.conf`) para RX 6750 XT
Modelo salvo em [`scripts/linux/run.conf.rx6750xt.example`](../scripts/linux/run.conf.rx6750xt.example):
- Na primeira execução padrão (`VICTORY_HW_RT=1`, upscaler `Built in` `720p -> 1080p`, sem FG): `19.4 FPS` (`GPU 100%`, `VRAM 10.3/11.8 GB` = 93%).
- Ajuste aplicado:
  - `VICTORY_HW_RT=0` (libera ~1,9 GB de VRAM e alivia a GPU RDNA 2)
  - `VICTORY_FSR=quality`
  - `VICTORY_FIDELITYFX_FRAMEGEN=1` + `VICTORY_FIDELITYFX_FRAMEGEN_DIRECT=1` + `VICTORY_UI_PLANE=3840x2160`

## 6. Comandos de execução
- **Pelo terminal (direto):**
  ```bash
  cd /home/marcos/GTA6/VIctory-xmem && ./run.sh play
  ```
- **Pelo Xmemlauncher (Flatpak):**
  ```bash
  flatpak run --user io.github.tim_van_oudheusden.Xmemlauncher
  ```

## 7. Registro de testes e logs (2026-12-15)
Scripts de teste separados salvos em `scripts/linux/` (`test-1-series-s-fg.sh`, `test-2-xess-series-x.sh`, `test-3-xess-series-s.sh`):

1. **Teste A — `CONSOLE=series-x` + `VICTORY_HW_RT=0` + `VICTORY_FSR=balanced` + `FG:DIRECT` (`play-20261215-113600.log`):**
   - **Achado importante:** `VICTORY_HW_RT=0` não desliga o RT; ativa `software ray tracing fallback active`, mantendo a RX 6750 XT em `GPU 100% (49.7 ms)` / `~20.1 FPS` base (`VRAM 9.7/11.0 GB`, `XMEM 26% VRAM / 8.8 GB RAM`).
   - **Frame Gen (`fg_direct`):** funcionou normalmente (`real=20~28` + `gen=20~28` → ~40–55 FPS na tela, custo `~0.8 ms`), mas `FSR4 balanced` renderizou em `1128x634` sem sharpening (`0.0`), deixando o visual borrado.
2. **Teste B — `CONSOLE=series-x` + `VICTORY_PRESET=medium` + `VICTORY_HW_RT=1` + `VICTORY_XESS=quality` (`play-20261215-120140.log`):**
   - **XeSS 2.0.2 (`./setup.sh xess`):** rodou estável (`10.000+` frames, `0` falhas) em `1280x720 -> 1920x1080` sem Frame Gen, mas o resultado visual/FPS em Series X ainda não ficou satisfatório.
3. **Pendências para próxima rodada de testes:**
   - Testar `test-1-series-s-fg.sh` (`CONSOLE=series-s` + `FSR quality` + `SHARPNESS=0.5` + `FG:DIRECT`) e `test-3-xess-series-s.sh` (`CONSOLE=series-s` + `XeSS quality`) para aliviar GPU/VRAM e subir o FPS base.
