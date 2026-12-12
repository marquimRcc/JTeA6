# HandOff — Arquitetura e Plano AMD (RX 6750 XT 12 GB / Full HD)

**Data:** 2026-12-12 | **Workspace:** `C:\Users\marcos\Documents\JTeA6` | **Fork:** `https://github.com/marquimRcc/JTeA6` (`main` @ `53070ae`)

---

## 01. O objetivo
Montar e executar uma arquitetura específica para **AMD RDNA 2 (12 GB VRAM)** no Windows 11 para rodar o runtime de compatibilidade Xbox Series (`GTA VI`) em **Full HD (1920×1080)** com estabilidade (`>= 30 FPS`, sem *device removed* e sem estouro de VRAM/RAM).

**Hardware alvo (confirmado neste PC):**
- **OS:** Windows 11 Pro (`10.0.26200`, x64 — D3D12 SM 6.6 e bindless heaps nativos)
- **CPU:** Intel Core i5-12400F (6 núcleos / 12 threads, AVX2)
- **RAM:** 31,83 GB DDR4 (`B660M GAMING X DDR4`)
- **GPU:** AMD Radeon RX 6750 XT (12 GB GDDR6, RDNA 2, driver `32.0.21045.29003`)
- **Armazenamento:** `C:` com apenas `35,2 GB` livres; `D:` (`677,7 GB` livres) e `G:` (`245,7 GB` livres)

---

## 02. Em que pé está
- **Repositório local:** clonado em `C:\Users\marcos\Documents\JTeA6` (`origin` → `marquimRcc/JTeA6`).
- **Base recomendada hoje (12/12/2026, PortWatch Lab):**
  - **`larpcity/larp` (`LarpCity`):** média AMD **30,3 FPS** (98 relatos), **10,0 GB VRAM**, `0,66 crashes/h`.
  - **`iceboerg00/larp-amd`:** média AMD **27,3 FPS** (179 relatos), **11,0 GB VRAM**, `0,71 crashes/h`, com relato ativo sem crashes na **RX 6750 XT + Windows 11** (Issue #595).
- **Toolchain local:** `git` instalado; `rustc`/`cargo` e Visual Studio Build Tools **não instalados** (pronto para usar release pré-compilada, ou instalar Rust `1.98.1` caso vá compilar).
- **Monitoramento:** automação diária (`12:00 America/Sao_Paulo`) configurada e histórico salvo em `watch-log.md`.

---

## 03. Arquivos envolvidos

### Arquitetura específica para AMD RDNA 2 (12 GB / Full HD)
```text
[victory.toml (D:\victory-data)]  --> game_dir, cache_dir, data_dir (fora do C:\)
        │
        ▼
[Launcher Full HD AMD]            --> VICTORY_OUTPUT=1920x1080, VICTORY_RELAY=0 (RDNA 2),
        │                             sem Frame Gen (fg_proxy=off), 6 workers (6C/12T)
        ▼
[victory-loader + victory-hle]    --> Mapeia PE32+ x64, DirectStorage (6 workers), saves
        │
        ▼
[victory-gpu (D3D12.X → D3D12)]   --> Residency <= 32 GB RAM + orçamento 12 GB VRAM
        │                             (LEVELS_ON_DEMAND=1, CARD_BUFFERS_MB=1024)
        ▼
[victory-shader (DXIL SM 6.6)]    --> Compila/cacheia shaders RDNA 2 em D:\victory-data\cache
```

### Arquivos principais do projeto e monitoramento
- Config e build: `Cargo.toml`, `rust-toolchain.toml` (`1.98.1`), `victory.example.toml`
- Launchers base: `Play-VIctory.cmd`, `Play-VIctory-AMD.cmd`, `scripts/play.ps1`
- GPU / Memória / Resolução:
  - `crates/victory-gpu/src/host.rs` (controle de `VICTORY_RELAY` em RDNA 2)
  - `crates/victory-gpu/src/residency.rs` (`limited_host_ram()` para `<= 32 GiB`)
  - `crates/victory-gpu/src/shadow.rs` (`default_card_mb` / `VICTORY_CARD_BUFFERS_MB`)
  - `crates/victory-gpu/src/pipeline/make.rs` (`VICTORY_PIPELINE_WORKERS`)
  - `crates/victory-loader/src/resolution.rs` (`VICTORY_OUTPUT`, `VICTORY_RENDER_SCALE`)
- Monitoramento:
  - `C:\Users\marcos\.gemini\config\sidecars\cool-fox-rx6750xt-watch\sidecar.json`
  - `C:\Users\marcos\.gemini\config\sidecars\cool-fox-rx6750xt-watch\watch-log.md`

---

## 04. O que mudou
1. **Fork criado e clonado:** `marquimRcc/JTeA6` em `C:\Users\marcos\Documents\JTeA6`.
2. **Diagnóstico de hardware concluído:** validado suporte nativo D3D12 SM 6.6 + Mesh Shaders na RX 6750 XT, AVX2 no i5-12400F e proteção de 32 GB RAM.
3. **Automação diária criada e migrada:** após o takedown do repo original, o monitoramento foi atualizado para acompanhar `portwatch-vi.xyz/data/community.json`, `larpcity/larp`, `iceboerg00/larp-amd` e `lobomfz/VIctory-xmem` (#267 / #119).

---

## 05. O que deu errado e por quê
- **Queda do `DoubleGhosty/cool_fox` (01/12/2026):** onda de 11 notificações DMCA da Take-Two tirou do ar `Marvisak/VIctory`, `fxceless/victory-fork`, `DoubleGhosty/cool_fox` e ~7.900 forks (`404`/`451`).
- **Crash de ~1 min em RDNA 2 no Windows (`0x887A0007`):** os launchers `.cmd` forçavam `VICTORY_RELAY=2`, travando a fila secundária na RX 6750 XT. Contornado com `VICTORY_RELAY=0`.
- **Gargalo de VRAM em 1440p e Frame Gen na AMD:** em 1440p a RX 6750 XT (12 GB) fica `VRAM-bound` (`iceboerg00/larp-amd#595`), e o FSR Frame Generation gera *flicker*/*ghosting* na swap chain AMD (`#595`, `larpcity/larp#3106`).

---

## 06. Próximo passo
1. **Escolher a build para testar em Full HD (1080p):** baixar a release pré-compilada do **`larpcity/larp`** (ou **`iceboerg00/larp-amd`** como alternativa dedicada AMD).
2. **Configurar `victory.toml` fora do `C:\`:** apontar `game_dir` para o seu dump (`game_scarlett_master.exe`) e colocar `cache_dir` + `data_dir` em `D:\victory-data\` (poupando os `35,2 GB` do `C:\`).
3. **Aplicar o perfil Full HD RX 6750 XT:** rodar em `1920x1080`, `VICTORY_RELAY=0`, `VICTORY_CARD_BUFFERS_MB=1024`, `VICTORY_LEVELS_ON_DEMAND=1`, `6` workers de DirectStorage e **Frame Generation desligado** (`fg_proxy = off`).
