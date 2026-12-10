# Benchmark Linux — RX 6750 XT em 1080p

O script `scripts/bench-rx6750xt-linux.sh` roda dois cenários:

- `VICTORY_OUTPUT=1920x1080` + `VICTORY_FSR=performance`
- `VICTORY_OUTPUT=1920x1080` + `VICTORY_FSR=quality`

Cada cenário é repetido três vezes por padrão. O script mantém `run.conf` intacto e aplica as opções somente na execução:

```text
VICTORY_BVH_BUILDER=0
VICTORY_FIDELITYFX_FRAMEGEN=0
VICTORY_CARD_PULL=0
```

Ele coleta hardware, Vulkan, FPS, frametime, uso de GPU, temperatura, VRAM e RAM. Cada execução dura 180 segundos por padrão.

## No RegataOS

Dentro do checkout do projeto:

```bash
sudo zypper refresh
sudo zypper install vulkan-tools MangoHud coreutils pciutils util-linux
chmod +x scripts/bench-rx6750xt-linux.sh
BENCH_SECONDS=180 BENCH_REPEATS=3 ./scripts/bench-rx6750xt-linux.sh
```

Se o projeto ainda não estiver preparado, faça primeiro:

```bash
./install-launcher.sh --check
./setup.sh victory
./setup.sh fsr4
```

O script não instala o jogo, não altera arquivos do jogo e não modifica `run.conf`. O resultado fica em `local/bench-rx6750xt/<data>/summary.txt`.

Para um teste rápido:

```bash
BENCH_SECONDS=60 BENCH_REPEATS=1 ./scripts/bench-rx6750xt-linux.sh
```
