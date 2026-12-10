# Benchmark Windows — RX 6750 XT em 1080p

O script `scripts/bench-rx6750xt-windows.ps1` executa três repetições de cada cenário:

- 1920×1080 + `VICTORY_FSR=performance`
- 1920×1080 + `VICTORY_FSR=quality`

Em ambos, RT/BVH, frame generation e `VICTORY_CARD_PULL` ficam desligados. As variáveis são aplicadas apenas ao processo do teste; o `run.conf` não é alterado.

## Preparação

Abra o PowerShell no checkout e confirme que `VICTORY_GAME_DIR` aponta para a pasta que contém `game_scarlett_master.exe`:

```powershell
$env:VICTORY_GAME_DIR = 'D:\caminho\para\a\pasta\do\jogo'
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\bench-rx6750xt-windows.ps1
```

O script coleta CPU, GPU, driver, RAM, logs do launcher e logs de execução. Cada caso dura 180 segundos e o resultado fica em `bench-rx6750xt-windows\<data>\summary.txt`.

Para uma validação rápida:

```powershell
.\scripts\bench-rx6750xt-windows.ps1 -SecondsPerRun 60 -Repeats 1
```

Use a mesma área do jogo em todas as execuções. O script encerra o processo ao atingir o tempo configurado; ele não modifica arquivos do jogo.
