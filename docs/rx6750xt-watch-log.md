# Registro de Monitoramento — cool_fox (RX 6750 XT / >= 30 FPS)

## Perfil alvo do usuário
- **CPU:** Intel Core i5-12400F (6C/12T, AVX2)
- **RAM:** 32 GB (31,83 GB utilizáveis)
- **GPU:** AMD Radeon RX 6750 XT (12 GB VRAM, RDNA 2) — monitor 2560x1440
- **SO:** Windows 11 Pro (x64, D3D12 SM 6.6 nativo)
- **Repositório monitorado:** `https://github.com/DoubleGhosty/cool_fox` (fork local em `C:\Users\marcos\Documents\JTeA6`)

## Critérios de alerta
1. Relatos, PRs, releases ou documentação sobre **AMD RDNA 2 / 12 GB VRAM** ou placas equivalentes (**RX 6700 XT, RX 6750 XT, RX 6800** e afins), incluindo evolução da **Issue #139** (RX 6750 XT).
2. Evidência concreta de desempenho jogável no **mundo** de **pelo menos 30 FPS (<= 33,3 ms/frame)** com estabilidade visual/sem crashes graves (ou avanços arquiteturais medidos como *Unified memory layer*, *Async present*, *Descriptor-table patching* que atinjam esse patamar).

## Histórico de verificações
- **2026-11-29 (Execução inicial / teste):**
  - **Commit mais recente (`upstream/main`):** `53070ae` (`replay --retranslate: translate for the capture's host`)
  - **Release mais recente:** `v2026.11.29.02` (`2026-11-29T02:17:40Z`)
  - **Achado específico para RX 6750 XT — Issue #139 (aberta, atualizada em `2026-11-29T02:32:20Z`):** relato idêntico à sua placa (`RX 6750 XT 12 GB`, driver `32.0.21045.29003`, Windows 11). Rodando o mundo a **4–6 FPS** (`Play-VIctory-4GB.cmd`, build `diag`) e sofrendo `DXGI_ERROR_DEVICE_RESET` (`0x887A0007`) após ~1 min (`8.4k–12.1k ID3D12Heap` vivos). `DoubleGhosty` pediu reteste com `VICTORY_RELAY=0` para isolar hang da fila de relay em RDNA 2.
  - **Status da meta (>= 30 FPS em RDNA 2 / 12 GB):** **NÃO atingida.**
- **2026-12-01 (Verificação manual):**
  - **Commit mais recente (`upstream/main`):** `75b1568` (`draw: VICTORY_SKIP_DRAWS=1 sends no draw to the card, to measure the CPU's side`)
  - **Releases mais recentes:** `v2026.11.30.01` (`2026-11-30T14:43:37Z`) e `v2026.12.01.01` (`2026-12-01T13:20:34Z`)
  - **Avanço na Issue #139 (RX 6750 XT 12 GB, ainda aberta, último comentário `2026-11-29T23:06:49Z`):**
    - Crash de ~1 min (`DEVICE_RESET`) **resolvido para RDNA 2 no Windows** nos commits `79b07f21` e `970dc2bc`: com `VICTORY_RELAY=0` (agora padrão automático para RDNA 2 ou anterior no Windows), o usuário rodou sessões de **10–14 min sem queda** e descartou leak de memória (~9.1–9.2 GB estáveis).
    - **Desempenho medido na RX 6750 XT (`VICTORY_RELAY=0`, release):** 3.4–3.5 FPS no `Play-VIctory-4GB.cmd` padrão, subindo para **4.9 FPS** com `VICTORY_CARD_BUFFERS_MIN_KB=64` e `VICTORY_CARD_BUFFERS_MB=2048` (preparing 49 ms, copy-back 20 ms, GPU 122 ms); autor recomendou usar `Play-VIctory.cmd` em placas de 12 GB.
    - Pendência aberta na #139: 130 avisos de `COPY_DEST` no caminho sem relay.
  - **Outras referências AMD recentes:** `RX 7800 XT` (#181) a 5–7 FPS; `RX 9070 XT` + `9950X3D` (#180) a 20–21 FPS com `VICTORY_PORT_CONSTANTS=0`. Entraram PRs de CPU/memória (#186, #188, #189, #190 `fast`, #195) e correções AMD (#175 crash DXIL, #182 flicker em árvores), mas sem medição >= 30 FPS em RDNA 2 ainda.
  - **Status da meta (>= 30 FPS em RDNA 2 / 12 GB):** **NÃO atingida** (estabilidade melhorou muito na RX 6750 XT, mas FPS medido segue em ~4.9 FPS).
- **2026-12-04 (Verificação manual):**
  - **`DoubleGhosty/cool_fox` fora do ar (404):** após onda de 11 avisos DMCA da Take-Two em `2026-12-01` (que derrubou `Marvisak/VIctory`, `fxceless/victory-fork`, `DexNom/VIctory`, `kelvaroq`, `VIctory-NVIDIA`), `DoubleGhosty/cool_fox` e a Issue #139 retornaram `404 Not Found`. O fork local `marquimRcc/JTeA6` segue ativo no GitHub (re-parented para `nooizew-afk/cool_fox`).
  - **Desempenho AMD atual (PortWatch Lab `community.json` em `2026-12-04T19:44Z`, 2.681 testadores / 4.696 relatos):**
    - `lobomfz/VIctory-xmem`: **18,6 FPS** em AMD (81 relatos, 13 GB VRAM, 0,32 crashes/h) — possui issues abertas para **RX 6750 XT (#267)** e **RX 6700 XT (#119)** (conteúdo detalhado não pôde ser lido por falha pontual de DNS local para `api.github.com`).
    - `ReTerryDavis/ReVIctory`: **17,7 FPS** em AMD (131 relatos, 12 GB VRAM, 0,35 crashes/h).
    - `ByBogdy/victory-bogdy` (Windows x64 + AMD): **17,0 FPS** em AMD (21 relatos, 12 GB VRAM, 30 GB RAM, 0,18 crashes/h).
    - `eikkapine/victory-amd`: **16,9 FPS** em AMD (234 relatos, 13,3 GB VRAM, 0,24 crashes/h).
    - `Skrills68/Valhalla-xmem`: **22,3 FPS** em AMD (7 relatos, amostra menor).
  - **Status da meta (>= 30 FPS em RDNA 2 / 12 GB):** **NÃO atingida** (subiu de ~4,9 FPS no `cool_fox` para ~16–19 FPS nos sucessores AMD, mas ainda abaixo de 30 FPS; além disso, a automação precisa ser migrada do `DoubleGhosty/cool_fox` [404] para os novos alvos ativos).
- **2026-12-07 (Verificação web):**
  - **Teste específico na RX 6750 XT — `lobomfz/VIctory-xmem` PR #267 (publicado em 2026-12-02):** ajuste de reserva de RAM/VRAM e textura elevou a média de **19,3 para 22,3 FPS** em uma sessão release estável; VRAM ficou em **8,92 GB** e não houve `pin failed`. O teste ainda registrou artefato temporário em rosto/texturas. Na configuração diagnóstica, a média ficou em **~22 FPS**, com 1% low de **10,7–11,2 FPS**.
  - **Dados agregados mais recentes (`community.json`, atualizado `2026-12-07T00:21:53Z`):** `VIctory-xmem` marcou **20,8 FPS** (115 relatos; faixa 19,7–21,9), com **21,3 FPS** nos relatos AMD e 0,29 crashes/h. O agregado é de várias GPUs AMD, não exclusivamente RX 6750 XT.
  - **Estabilidade:** o relato de congelamento específico da RX 6750 XT no `VIctory-xmem` foi encerrado em **2026-12-04** via #466, mas a evidência disponível não confirma ausência de travamentos em sessões longas no cenário Windows/i5-12400F.
  - **Renderização:** outro teste confirmou mais de 10 min no prólogo em RX 6750 XT sem `device removed`, com geometria 3D visível usando fallback experimental de apresentação 1440p; não publicou FPS de jogo.
  - **Fontes:** `https://github.com/lobomfz/VIctory-xmem/pull/267`, `https://github.com/4lwayz/portwatch-vi/blob/main/data/community.json`, `https://github.com/lobomfz/VIctory-xmem/issues/436`, `https://gf.openbay.app/Marvisak/VIctory/issues/841`.
  - **Status da meta (>= 30 FPS em RDNA 2 / 12 GB):** **NÃO atingida**. Houve melhora concreta de ~4,9 FPS no `cool_fox` para ~22,3 FPS em teste específico do sucessor, mas ainda sem 30 FPS estáveis comprovados.


- **2026-12-08 (Verificação web):**
  - **Teste fixo atualizado para RX 6750 XT:** `VIctory-xmem` marcou **18 FPS medianos** em 3 testes no PortWatch Lab, em 1440p upscaled para 4K, RT desligado e sem frame generation. `larp-amd` marcou 17 FPS e `ReVIctory` 6 FPS no mesmo comparativo.
  - **Referência próxima — RX 6700 XT 12 GB + Ryzen 5 5600:** relato individual em Linux, 1440p, RT desligado, registrou **20–33 FPS** com FSR4 Performance e **20–30 FPS** com FSR4 Quality. FSR4 veio via OptiScaler; frame generation causou lag e não ultrapassou 30 FPS. Não é diretamente comparável ao Windows/i5-12400F.
  - **Ajuste promissor para RDNA 2:** em RX 6700 XT, `VICTORY_CARD_PULL=0` reduziu o custo de cópias lentas e produziu 18,5–20 FPS; ainda não confirmado especificamente na RX 6750 XT.
  - **Novos relatos AMD no sucessor:** foram abertas issues sobre GPUVM faults, crashes do compositor e anomalias gráficas em 07–08/12; não são específicos da RX 6750 XT, mas mostram que a estabilidade ainda está em evolução.
  - **Status da meta (>= 30 FPS em RDNA 2 / 12 GB):** **NÃO atingida**. O melhor resultado comparável atual para a RX 6750 XT é ~18 FPS; há relatos isolados de 20–33 FPS em RX 6700 XT com FSR4/OptiScaler, sem comprovação de 30 FPS estáveis.

