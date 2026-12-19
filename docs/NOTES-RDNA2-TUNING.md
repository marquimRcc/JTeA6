# RadeonVI (GTA 6) — Diagnóstico, Ajustes e Aprendizados (RegataOS 26 + RX 6750 XT)

Data: 2026-12-18  
Hardware: Intel Core i5-12400F (6C/12T) · AMD Radeon RX 6750 XT 12 GB (RDNA2 / Navi 22, ReBAR ON) · 32 GB RAM · Monitor 2560×1440 (`DisplayPort-2`)  
Stack: RegataOS 26 (X11 / KDE) · Mesa 26.1.3 (RADV) · Kernel `7.0.10-lp160.20-default` · `GE-Proton11-19-x86_64` · `RadeonVI v0.8.7/v0.8.8`

---

## 1. Diagnóstico: Causas Raiz Encontradas

### A. Queda severa para ~9 FPS (`mclk` travado em 96 MHz)
- **Sintoma:** GPU em `99–100%` puxando apenas `~65 W`, VRAM (`mclk`) travada em `0: 96Mhz *` (mesmo tentando forçar `power_dpm_force_performance_level=high`), causando `95 ms` na fila gráfica.
- **Causa raiz:** `VariableRefresh=true` (FreeSync) ativado em `/etc/X11/xorg.conf.d/20-amdgpu.conf` combinado com **165 Hz** no monitor `2560×1440` deixa o intervalo de *vblank* curto demais para o *re-training* GDDR6 em RDNA2/Navi 22, fazendo o driver `amdgpu` travar o clock de memória em `96 MHz`.
- **Solução comprovada:** Manter o monitor em **`144 Hz` com FreeSync ativo** — destrava imediatamente o `mclk` para `3: 1124Mhz *` sem custo de FPS e mantendo VRR funcionando.

### B. Conflito do CoreCtrl sobrescrevendo CPU e GPU DPM
- **Sintoma:** `cpupower frequency-set -g performance` e `gpuclockctl 0 set high` eram revertidos em ~2 segundos para `powersave` / `auto`. Ao fechar o CoreCtrl, a ventoinha da GPU ficava presa em `38%` (`pwm1_enable=1` manual).
- **Solução comprovada:** No perfil global do CoreCtrl (`~/.config/corectrl/profiles/_global_.ccpro`), deixar **CPU desativada** (`Não controlar`) e **GPU Modo de desempenho = Não controlar**, mantendo apenas a **Curva de ventoinha** ativa.

### C. Crashes após alguns minutos (`0x887A0005` / `GPUVM fault` / `ring gfx_0.0.0 timeout` + congelamento Xorg)
- **Sintomas:**
  1. No Mesa `26.1.3` do sistema: `radv: GPUVM fault (SQC data, PERMISSION_FAULTS: 3)` por ausência da mitigação de hardware RDNA2 `has_smem_with_null_prt_bug` (`ac_nir_fixup_smem_loads_null_prt` / `RADEON_FLAG_EMULATE_SPARSE_RESIDENCY`).
  2. No Mesa `26.3.1` compilado pelo `VIctory-xmem`: eliminou o `GPUVM fault`, mas os **384 KB de `mesa.patch`** (`RADV_LAZY_L2_WRITEBACK=3`, `pre-RB flush`, `RADV_UM_AHEAD_WAIT`, `aco_insert_waitcnt`) causavam `ring gfx_0.0.0 timeout` → `MODE1 reset` → `VRAM is lost` → `Xorg SIGABRT` em `libgallium-26.1.3.so` (congelando a tela no X11).
  3. O `~/.config/gamemode.ini` (`amd_performance_level=high`) sobrescrevia `LARP_GPU_PERF=0` via `gamemoderun`; ao desligar `LARP_GAMEMODE=0`, perdia-se o `inhibit_screensaver=1`, expondo o jogo ocioso ao `DimDisplay` (5 min) e `DPMS` (10 min) do KDE.
- **Solução definitiva validada (>10 min contínuos no mundo 3D, 0 erros):**
  1. **Mesa `26.3.1` 100% vanilla** compilado em `/home/marcos/GTA6/RadeonVI/mesa-26.3.1-vanilla/` (mantém `has_smem_with_null_prt_bug = 1` + `LARP_BARRIER_PFP_SYNC=1`, zero patches experimentais do `VIctory-xmem`).
  2. Em `/home/marcos/GTA6/RadeonVI/engine/linux.env`:
     - `MESA_ICD="/home/marcos/GTA6/RadeonVI/mesa-26.3.1-vanilla/share/vulkan/icd.d/radeon_icd.x86_64.json"`
     - `export LARP_FSR_SWAPCHAIN=0`
     - `export LARP_ASYNC_COMPUTE=0`
     - `export LARP_VKD3D_HEAP_ROBUSTNESS=1`
     - `export LARP_HEAP_DIRECT=0`
     - `export LARP_GPU_PERF=0`
     - `export LARP_GAMEMODE=0`
  3. Em `/home/marcos/GTA6/RadeonVI/play.sh`: inibição nativa de energia/tela com **`kde-inhibit --power --screenSaver`** + **`xset s off -dpms`** (restaurando ao sair), mantendo `GPU DPM = auto`, `144 Hz` e CPU `performance`.

---

## 2. Ajustes Aplicados

### `/home/marcos/GTA6/RadeonVI/play.sh`
Script completo com preparação automática (sem precisar de `sudo` manual) e verificação pré-lançamento:
1. Ajusta `DisplayPort-2` para `144 Hz` automaticamente se estiver acima de `145 Hz`.
2. Sobe CPU para `performance` via `/usr/libexec/cpugovctl` e GPU DPM para `high` via `/usr/libexec/gpuclockctl` (usando regras polkit do GameMode) e restaura ao sair (`trap cleanup EXIT`).
3. Executa `[RadeonVI Pre-Check]` exibindo: Monitor (`Hz`), CPU gov, GPU DPM, VRAM (`mclk`) e estado da Fan (alertando se CoreCtrl estiver revertendo DPM ou se fan manual ficou presa).
4. Ativa o **MangoHud** usando o perfil do RegataOS (`~/.config/regataos-gcs/MangoHud.conf` com fallback para `~/.config/MangoHud/MangoHud.conf`).
5. Lança com `--resolution 2560x1440 --sdr --aniso 16`.

### `/home/marcos/GTA6/RadeonVI/engine/linux.env`
- `LARP_PERF_OVERLAY=1`
- `export LARP_FSR_SWAPCHAIN=0`
- `export LARP_ASYNC_COMPUTE=0`
- `export LARP_VKD3D_HEAP_ROBUSTNESS=1`
- `export LARP_HEAP_DIRECT=0`

### `/home/marcos/GTA6/RadeonVI/data/7952987A/settings.ini`
- `frame_rate = 60`
- `upscaler = fsr` / `upscaler_mode = quality` (`1706×960 → 2560×1440`) / `upscaler_sharpening = 0.4`
- `frame_generation = 2x` / `frame_generator = fsr`
- `depth_of_field = off`, `heat_haze = off`, `motion_blur = off`
- `draw_scale = 70%`, `crowd_density = 75%`, `traffic_density = 75%`

---

## 3. Verificações e Resultado Final (Print MangoHud)

- **`/home/marcos/GTA6/RadeonVI/play.sh --check`**:
  - `Monitor : 144.00 Hz`
  - `CPU gov : performance`
  - `GPU DPM : high`
  - `VRAM    : 3: 1124Mhz *`
  - `Fan GPU : CoreCtrl (curva ativa)`
  - `Ready (0 warning(s))`
- **Resultado em jogo (MangoHud em mundo aberto dirigindo):**
  - **FPS:** `48 FPS` (`20.9 ms` frame time estável no gráfico)
  - **GPU:** `74%`, `2400 MHz`, `63 °C`
  - **CPU:** `90%`, `4000 MHz`, `52 °C`
  - **VRAM:** `8.9 GB` | **RAM:** `13.3 GB`
  - **Estabilidade:** Sem crashes (`0x887A0005` / `GPUVM fault` resolvido).

---

## 4. Uso Diário
- Para jogar: `/home/marcos/GTA6/RadeonVI/play.sh`
- Atalhos: `Shift direito + F12` (MangoHud) · `F9` (overlay RadeonVI) · `F10` (menu gráfico)

---

## 5. Investigação Aprofundada (18/12 — Tarde): `ring gfx_0.0.0 timeout` Persistente no RadeonVI v0.8.7

### Fatos confirmados (kernel + telemetria + logs)
- **Kernel (`/var/log/messages`):** todos os 5 crashes analisados no **Mesa `26.3.1` vanilla** (`15:31:32`, `15:47:47`, `16:12:09`, `16:15:58`, `16:37:01`) foram clones exatos:
  - `amdgpu 0000:03:00.0: ring gfx_0.0.0 timeout, signaled seq=N, emitted seq=N+2` na thread `vkd3d_queue` (`Process main`) → `Ring gfx_0.0.0 reset failed` → `MODE1 reset` → `VRAM is lost due to GPU reset!`.
  - **Zero** `GPUVM fault`, `VM_L2`, `SDMA`, `SMU error` ou `PCIe AER`.
- **Assinatura de hardware (`last-telemetry.log` às `17:01:34`):** GPU fria (`edge 49 °C`, `junction 61 °C`, `mem 66 °C`) travando com **`busy=99%` e `mem=0%`** (`PPT 87 W`) — padrão inequívoco de **loop infinito em shader / hang puro no pipeline gráfico**.
- **Congelamento da tela no X11:** todo `MODE1 reset` zera a VRAM e derruba o Xorg com `SIGABRT` em `/lib64/libgallium-26.1.3.so` (`AIGLX: Suspending AIGLX clients for VT switch`). O autologin do SDDM (`/usr/lib/sddm/sddm.conf.d/00-general.conf`) sempre volta para `default.desktop` (X11). No Wayland (`16:12:09`), o desktop sobreviveu ao `GPU reset(1)`.
- **Piscar das árvores:** persistiu mesmo com `FG=off`, `draw_scale=100%` e `LARP_RT=off`.

### Causas definitivamente descartadas no RadeonVI v0.8.7 (todas testadas hoje)
- ❌ Mesa `26.1.3` vs `26.3.1` patcheado vs `26.3.1` vanilla
- ❌ `VariableRefresh=true` (desativado em `/etc/X11/xorg.conf.d/20-amdgpu.conf`, confirmado `VariableRefresh: disabled`)
- ❌ X11 vs Wayland (no Wayland não congela o PC, mas o `ring gfx_0.0.0 timeout` continua ocorrendo)
- ❌ `GPU DPM = high` vs `auto`, `gamemode` (`LARP_GAMEMODE=0`), `DPMS`/PowerDevil (`kde-inhibit`)
- ❌ `Frame Generation 2x` vs `off`, `draw_scale 70%` vs `100%`, `MangoHud`
- ❌ `LARP_HEAP_DIRECT` (`0` vs `1`), `LARP_ASYNC_COMPUTE=0`, `LARP_FSR_SWAPCHAIN=0`, `LARP_VKD3D_HEAP_ROBUSTNESS=1`
- ❌ `LARP_AMD_GRAPHICS_REPLACE=0` + `LARP_ALIAS_SHARE=0` (inclusive travou em 5 s quando combinado com `LARP_NO_LIVE_QUADS=0`)
- ❌ `LARP_NO_LIVE_QUADS=1` (adicionado em `engine/linux.env`; entrou no mundo em `17:21:47` e travou novamente em `17:22:59`)
- ❌ `RADV_DEBUG=syncshaders` (empilhou `8 submissions / 132 lists` e acelerou o timeout)
- ❌ `VKD3D_CONFIG_EXTRA=fault` (muda `interface_key` do `vkd3d-proton` e deixa a compilação ~50× mais lenta; usar apenas `breadcrumbs` sem `fault` quando precisar de diagnóstico)
- ❌ Temperatura e falta de VRAM/RAM

### Evidências comparativas na mesma RX 6750 XT
- **`VIctory-xmem` (este mesmo Linux, kernel `7.0.10`, em `15/12`):** ~37 min no mundo 3D com `VICTORY_HW_RT=1`, `UMU-Proton-11.0-2e` e `vkd3d-proton` custom → **0 erros, 0 travamentos, desligamento limpo**.
- **`RadeonVI v0.8.7` com `LARP_RT=off`:** estável sem travar (porém sombras pretas e iluminação estourada sem os 14 shaders `RT-HOST`).

### 6. Solução Validada à Noite (18/12) — Estabilização do Ray Tracing + Análise de Foliage Flickering
- **Análise do `last-devcoredump.bin` (5,9 MB):**
  - `mmGCVM_L2_PROTECTION_FAULT_STATUS = 0x0` (`UTCL2_BUSY=0`, `EA_BUSY=0`, `SDMA` em dia).
  - Hang puro no pipeline gráfico dentro de `IB2` com `SE0` e `SE1` idênticos (`0x2b000014`: `GE_BUSY + PA_BUSY + SC_BUSY + SPI_BUSY + TA_BUSY + TCP_BUSY`, `CB_CLEAN=1`, `DB_CLEAN=0`).
- **Descartados adicionais:** `LARP_SHADER_OPT=0`, `VKD3D_CONFIG_EXTRA=no_descriptor_heap` isolado e `LARP_AMD_GRAPHICS_REPLACE=0`.
- **Combinação que estabilizou o jogo com RT ligado, FPS e imagem normais (gravada em `engine/linux.env`):**
  - `export VKD3D_CONFIG_EXTRA=no_descriptor_heap`
  - `export LARP_RT_WHOLE=1` (desativa `sparse residency` nos buffers de estrutura BVH e pool de posições do RT)
  - `export LARP_RT_FAST_TRACE=0` (desativa `PREFER_FAST_TRACE` nas BVHs)
  - `export LARP_RT_COPY_SRV=0` (usa `d3dcompiler_47.dll` nativo de 4,3 MB)
  - `export LARP_BARRIER_PFP_SYNC=1` (**obrigatório** no Mesa 26.3+ RADV: com `=0`, causou regressão e hang após ~6 min em `test-community-flicker.log` na `submission 92128` por leitura de `ExecuteIndirect` antes do flush do `BatchCull`)
  - Sessão **Plasma (Wayland)** ativa (evita congelamento de desktop caso ocorra `MODE1 reset` — o jogo apenas congela ~7 s e fecha).
- **Testes adicionais descartados à noite (18/12):**
  - `LARP_MIP_BIAS=0` (`test-mipbias0.log`): estável, mas arbustos/árvores continuam piscando branco.
  - `LARP_LIGHTING_SPLIT=0 LARP_P11_SPLIT=0 LARP_TITLE_LEVEL_BIAS=0 LARP_MIP_BIAS=0` (`test-community-flicker.log`): arbustos continuaram piscando.
  - `LARP_KILLS_GO_ON=all` (`test-killsgoon.log`): rodou ~8 min, mas voltou a dar `0x887A0005` (`59b1ba494f18c894` da lista `RDNA_DISCARD_PROGRAMS` estava em voo na `submission 124920`) e arbustos continuaram piscando.
- **Foliage Flickering / Shimmering residual (árvores e arbustos menores piscando branco intermitente) + próximos passos:**
  - Fenômeno conhecido como **Foliage Flickering / Temporal Shimmering** (*HDR Overflow `+Inf` Fireflies* acima de `65024` em `R11G11B10_FLOAT` + *Alpha-Test / Dither Stipple Temporal Flicker* no FSR/FG + *GPU Batch-Culling Flicker*).
  - Causa identificada no código: o `VIctory-xmem` possui o passe *Stage 2 anti-flicker* (`VICTORY_HDR_CLAMP` em `±65024` e `VICTORY_PLACED_BY_VIEW` para `CS_Tree_BatchCull`), além de RT BVH64 nativo, ausentes no `RadeonVI v0.8.7`.
  - **Ao retomar:** (1) testar `cd /home/marcos/GTA6/VIctory-xmem && ./run.sh play VICTORY_OUTPUT=2560x1440` para confirmar ausência do flicker nos arbustos; (2) se quiser corrigir no `RadeonVI`, testar `LARP_SEND_AS_PREPARED=0` para estabilidade e portar `VICTORY_HDR_CLAMP` + `VICTORY_PLACED_BY_VIEW` para `repo`.
