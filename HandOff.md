# HandOff — Arquitetura e Plano AMD (RX 6750 XT 12 GB / Full HD)

**Data:** 2026-12-13 | **Workspace:** `C:\Users\marcos\Documents\JTeA6` | **Fork:** `https://github.com/marquimRcc/JTeA6` (`main` @ `53070ae`)

---

## 01. O objetivo
Montar e executar uma arquitetura específica para **AMD RDNA 2 (12 GB VRAM)** no Windows 11 para rodar o runtime de compatibilidade Xbox Series (`GTA VI`) em **Full HD (1920×1080)** com estabilidade (`>= 30 FPS`, sem *device removed* e sem estouro de VRAM/RAM).

**Hardware alvo (confirmado neste PC):**
- **OS:** Windows 11 Pro (`10.0.26200`, x64 — D3D12 SM 6.6 e bindless heaps nativos)
- **CPU:** Intel Core i5-12400F (6 núcleos / 12 threads, AVX2)
- **RAM:** 31,83 GB DDR4 (`B660M GAMING X DDR4`)
- **GPU:** AMD Radeon RX 6750 XT (12 GB GDDR6, RDNA 2, driver `32.0.21045.29003`)
- **Armazenamento:**
  - `C:` com pouco espaço livre (não usar para dump nem cache de shaders).
  - NVMe `JogosWin` (`outros\GTA6\`, `~133 GB` livres): **local escolhido** para o dump + `larp-amd` (`cache\` e `data\`).
  - HDD `ArquivosTB` (`Jogos\outros\GTA.6.Recomp-InsaneRamZes\`): mantido apenas como backup (HDD lento para streaming DirectStorage).

---

## 02. Em que pé está
- **Runtime escolhido e instalado:** **`iceboerg00/larp-amd` `amd-4.7.3`** (release oficial de 13/12/2026), extraído no NVMe em `JogosWin\outros\GTA6\larp-amd\`.
- **Dump organizado no NVMe:** `game_scarlett_master.exe` movido para dentro de `JogosWin\outros\GTA6\GTA6.Xbox.v1.0.2.1-CYBERLEEK\` (junto a `levels.rpf`, `audio.rpf`, `gameos.xvd` e `MicrosoftGame.Config`).
- **Configuração e automação aplicadas para RX 6750 XT:**
  - `data\7952987A\settings.ini`: `1920x1080`, `borderless = on`, `frame_rate = 60`, `language = pt-BR`, `upscaler = fsr`, `upscaler_mode = performance` (ajustado via `F10`), `texture_detail = full`, `frame_generation = 2x` (`FSR 3.1.6` via `F10`), `antilag2 = on`, `motion_blur = off`.
  - `launcher.ini`: perfil Xbox Series X (`x`), `perf_overlay = small`, `defer_lists = on`, `list_priority = above`, `unpack_threads = 6` (6C/12T), `cache_dir = default` (fica no próprio NVMe em `larp-amd\cache\`).
  - `options.ini`: `pipeline_wait = 8` (reduz micro-engasgos ao dirigir), `gpu_debug = on`, `heap_first_lane = default`, `heap_nonuniform = default`, `no_live_quads = default`, `fg_proxy = off`, `record_priority = on`, `join_wake = on`.
  - **Windows / Adrenalin / Atalho:**
    - `pagefile.sys` movido de `D:` (HDD) para `E:\pagefile.sys` (NVMe `JogosWin`, `28672–32768 MB`), elevando o *commit limit* para **`59,8 GB`**.
    - Perfil `bin\larp.exe` no AMD Adrenalin com `AFMF 2.1`, `RSR`, `FSR Upscaling` e `Anti-Lag` desativados.
    - Primeira compilação de shaders concluída (`60.619` + `22.866` pipelines); mundo aberto (missão de barco) validado a **`28 (55) fps`** sem erros no `play.log` (logs salvos em `docs/sessions/2026-12-13/`).
    - Atalho criado na Área de Trabalho: `GTA VI (RX 6750 XT).lnk`.
  - **Scripts 1-clique criados em `larp-amd\`:**
    - `Play-RX6750XT.cmd`: resolve dinamicamente o caminho absoluto Windows de `..\GTA6.Xbox.v1.0.2.1-CYBERLEEK` em `game-dir.txt` e inicia `series-x.cmd`.
    - `Launcher-RX6750XT.cmd`: atualiza `game-dir.txt` e abre `launcher.cmd` (GUI).
    - `Prepare-Shaders-RX6750XT.cmd`: atualiza `game-dir.txt` e pré-compila shaders/pipelines (`-PrepareShaders`).
- **Toolchain local:** `git` instalado; `rustc`/`cargo` e Visual Studio Build Tools **não instalados** (usando release pré-compilada oficial).
- **Monitoramento:** automação diária (`12:00 America/Sao_Paulo`) configurada e histórico salvo em `watch-log.md`.

---

## 03. Arquivos envolvidos

### Arquitetura atual (`iceboerg00/larp-amd` `4.7.3` — RX 6750 XT / Full HD)
```text
[Play-RX6750XT.cmd]               --> Resolve game-dir.txt para ..\GTA6.Xbox.v1.0.2.1-CYBERLEEK
        │                             e chama series-x.cmd (bin\launch2.ps1)
        ▼
[launcher.ini + options.ini]      --> Xbox Series X (x), 6 DirectStorage workers,
        │                             pipeline_wait=8, gpu_debug=on, heap_*=default (RDNA 2)
        ▼
[data\7952987A\settings.ini]      --> 1920x1080, FSR Quality, Texture Detail Full,
        │                             Frame Gen OFF, Anti-Lag 2 ON, pt-BR
        ▼
[bin\larp.exe (D3D12.X → D3D12)]  --> Executa game_scarlett_master.exe no NVMe (JogosWin)
        │                             e grava cache/saves/logs em larp-amd\{cache,data,logs}
```

### Arquivos principais do setup e monitoramento
- **Setup Windows (NVMe `JogosWin\outros\GTA6\larp-amd\`):**
  - `Play-RX6750XT.cmd`, `Launcher-RX6750XT.cmd`, `Prepare-Shaders-RX6750XT.cmd`
  - `launcher.cmd`, `series-x.cmd`, `bin\launch2.ps1`, `bin\launcher2.ps1`, `bin\larp.exe`
  - `options.ini`, `launcher.ini`, `data\7952987A\settings.ini`, `game-dir.txt`
- **Referência/fork local:** `C:\Users\marcos\Documents\JTeA6` (base legada `VIctory`, mantida para referência histórica e monitoramento)
- **Monitoramento:**
  - `C:\Users\marcos\.gemini\config\sidecars\cool-fox-rx6750xt-watch\sidecar.json`
  - `C:\Users\marcos\.gemini\config\sidecars\cool-fox-rx6750xt-watch\watch-log.md`

---

## 04. O que mudou (12/12 → 13/12/2026)
1. **Migração definitiva de plano para `iceboerg00/larp-amd` (`amd-4.7.3`):** substituindo referências antigas de `VIctory` (`victory.toml`, `VICTORY_RELAY=0`, `VICTORY_CARD_BUFFERS_MB`, `VICTORY_LEVELS_ON_DEMAND`) pelo modelo atual de `options.ini`, `launcher.ini`, `settings.ini` e `LARP_*`.
2. **Correções nativas na `4.7.3` para RX 6000 e memória:**
   - **Sombras escuras na RX 6000 (Issue #1117):** corrigidas nativamente na `4.7.3` (compute queue restaurada; não é mais necessário forçar `ASYNC_COMPUTE=1`).
   - **Travamento no build inicial de pipelines (Issues #1140/#1142):** corrigido na `4.7.3` para PCs com pouca memória de commit livre.
   - **Alerta de memória Windows (Issues #1116/#1149/#1151):** o launcher agora verifica se **RAM + Page File >= 56 GB**.
3. **Instalação e automação concluídas no NVMe (`JogosWin`):** dump corrigido e `larp-amd-4.7.3` extraído e pré-configurado para 1-clique no Windows.

---

## 05. O que deu errado / cuidados conhecidos
- **Queda do `DoubleGhosty/cool_fox` (01/12/2026):** onda de DMCA da Take-Two tirou do ar `Marvisak/VIctory` e forks antigos.
- **Page File pequeno no Windows:** com 32 GB de RAM, se o arquivo de paginação estiver fixo/baixo (RAM + Page File < 56 GB), a compilação inicial de shaders/pipelines pode falhar por falta de commit memory. Manter o Page File em **"Gerenciado pelo sistema"** (preferencialmente em disco com espaço, fora do `C:`).
- **Gargalo de VRAM em 1440p e Frame Gen na AMD:** em 1440p a RX 6750 XT (12 GB) fica `VRAM-bound` (`#595`). Em 1080p mantém folga; caso teste FSR Frame Generation futuramente, desligar o **Anti-Lag global** no driver AMD Adrenalin e manter `fg_proxy = off` (`Frame generation pacing → larp`).

---

## 06. Próximo passo (no Windows 11)
1. **Confirmar Page File do Windows:** garantir que RAM + arquivo de paginação somam >= 56 GB (ou "Gerenciado pelo sistema" em drive com espaço).
2. **Desligar Anti-Lag global no AMD Adrenalin** para o executável `bin\larp.exe`.
3. **Executar a primeira compilação e teste:** dar duplo clique em **`Play-RX6750XT.cmd`** (ou **`Prepare-Shaders-RX6750XT.cmd`** se quiser compilar antes de abrir o jogo). A primeira compilação leva de **10 a 30 minutos**; os inícios seguintes levam segundos.
4. **Validar em jogo:** usar `F9` para conferir FPS/VRAM e `F10` para ajustes finos. Se houver qualquer crash (`-2005270523`), manter `gpu_debug = on` e verificar `logs\play.log`.

---

## 07. Plano para Linux (RegataOS)
Quando migrar ou testar no **Linux (RegataOS)** com a **RX 6750 XT (12 GB, RDNA 2)**:

1. **Priorizar `lobomfz/VIctory-xmem` (via `Xmemlauncher` / Proton):**
   - No Linux (`RADV` + `vkd3d-proton`), o `VIctory-xmem` é o build mais maduro e estável para RDNA 2 (`28,0 FPS` médios no PortWatch Linux com apenas `0,06 crashes/h`, e `41,8 avg FPS` / `36,8 median FPS` documentados em RDNA 2 no commit `8939d9a` de `2026-12-12`).
   - Usar **GE-Proton recente** e garantir **Resizable BAR (ReBAR)** ativo na BIOS.
   - **Cuidados para 12 GB VRAM + i5-12400F (6C/12T):**
     - Se usar o perfil `CONSOLE=series-s` para aliviar VRAM, manter saída em `1920x1080` (`2560x1440` é bloqueado nesse perfil — Issue `#1149`).
     - Caso falte VRAM, usar `VICTORY_MIP_DROP=1`.
     - Ficar atento ao possível gargalo de CPU 6C/12T na preparação de draw calls (`#1036`).
2. **Alternativa secundária para menor consumo de VRAM:**
   - Testar **`skuza-oss/vodka` (`v0.7.2+`)**, que no PortWatch consome ~`7,7 GB` de VRAM média e registra `30,0 FPS` no Linux (amostra menor: 5 relatos).


---

## 08. Provisionamento Autônomo `vodka-rdna` `v1.5.0-pre.4.1` via `git.gtahub.st` (2026-12-25)

- **Regra permanente de operação:** preservar 100% intactos `E:\outros\GTA6\larp-amd` (`amd-4.7.3`), os ambientes anteriores (`1.4.x` / `1.5.0-pre.2`), a pasta do jogo e a branch `main`.
- **Branch:** `feat/win-rx6750xt-vodka-rdna-1.5.0-pre4-1` (a partir da `main` @ `5b23e0a`).
- **App autônomo fora do chat (`pipeline-monitor`):** `scripts/monitor-setup-vodka-rdna-1.5.0-pre4-1.py` (`http://127.0.0.1:8765`)
  - Baixa `vodka-rdna-win64.zip` (`v1.5.0-pre.4.1`) direto de `git.gtahub.st` e valida `SHA-256` (`751959842f48141bd405df05f172b41517d0d30c1a6dd350fd8d427e92eabd51`).
  - Instala runtimes AMD e shaders de substituição `VODKA 0.9.0` via `git.gtahub.st`, isola `data/` e `cache/` em `E:\outros\GTA6\vodka-rdna-1.5.0-pre.4.1\`, faz backup e sincroniza o save mais recente (`2026-12-24 20:44:15`) com validação `SHA-256`, cria o atalho `GTA6 - RX6750XT (Vodka-RDNA 1.5.0-pre4.1).lnk` (`2560x1440`, `series-s`, `FSR Quality` + `Sharpening 0.3`) e executa `vodka.exe prepare-shaders --pipelines` automaticamente na Etapa 8.

### Correção aplicada (2026-12-25 16:20) — listras horizontais nas sombras
- **Causa:** pack `shader-replace` do VODKA `v0.9.0` usa tiles de sombra de 9 bits; a `pre.4.1` ainda lê 8 bits (Issues `#32`, `#39`, `#40` em `git.gtahub.st/VGLALALA/vodka-rdna`).
- **Correção:** pack `v0.8.1` (182 arquivos, SHA-256 validado, 0 divergências) copiado de `vodka-rdna-1.5.0-pre.2` para `vodka-rdna-1.5.0-pre.4.1\shader-replace`.
- **Backups (nada apagado):** `shader-replace.v0.9.0-bak-20261225-162019`, `shader-pack-manifest.v0.9.0-bak-20261225-162019.json` e `cache.v0.9.0-bak-20261225-162019`.
- **Cuidado:** no `vodka-launcher.exe` não usar "Install runtimes automatically", senão ele baixa o pack `0.9.0` de novo. O atalho `.cmd` não baixa nada.
- Quando sair build com o PR `#32` (suporte a 8 e 9 bits), pode voltar ao pack `0.9.x`.
