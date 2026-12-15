#!/usr/bin/env python3
import os
import shutil
import subprocess
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

BASE_DIR = Path("/home/marcos/GTA6")
REPO_DIR = BASE_DIR / "VIctory-xmem"
DUMP_DIR = Path("/run/media/marcos/JogosWin/outros/GTA6/GTA6.Xbox.v1.0.2.1-CYBERLEEK")
WIN_DATA_DIR = Path("/run/media/marcos/JogosWin/outros/GTA6/larp-amd/data/7952987A")
BACKUP_DIR = BASE_DIR / "saves-backup-windows"
LOG_FILE = BASE_DIR / "setup-victory-xmem.log"

STEPS = [
    "1. Verificação do Ambiente (RegataOS + RADV)",
    "2. Backup Seguro dos Saves do Windows",
    "3. Clone do Repositório lobomfz/VIctory-xmem",
    "4. Instalação do Xmemlauncher (Flatpak)",
    "5. Migração dos Saves (7952987A)",
    "6. Configuração Inicial RX 6750 XT (run.conf)",
    "7. Conclusão e Verificação Final",
]


class ProgressApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("VIctory-xmem — Instalador Linux (RX 6750 XT)")
        self.root.geometry("860x640")
        self.root.configure(bg="#111418")
        self.root.resizable(True, True)

        self.step_labels = []
        self.step_icons = []
        self.log_fp = open(LOG_FILE, "w", encoding="utf-8", buffering=1)

        self._build_ui()
        threading.Thread(target=self._run_pipeline, daemon=True).start()

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.root, bg="#111418", padx=22, pady=16)
        hdr.pack(fill="x")

        tk.Label(
            hdr,
            text="VIctory-xmem — Setup Linux (RegataOS)",
            font=("Sans", 16, "bold"),
            fg="#ffffff",
            bg="#111418",
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            hdr,
            text="Grand Theft Auto VI • AMD RDNA 2 (RX 6750 XT 12 GB) • Migração com Saves Preservados",
            font=("Sans", 10),
            fg="#38bdf8",
            bg="#111418",
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        # Progress card
        card1 = tk.Frame(self.root, bg="#181c22", padx=18, pady=14, highlightbackground="#262c36", highlightthickness=1)
        card1.pack(fill="x", padx=20, pady=(4, 12))

        top_row = tk.Frame(card1, bg="#181c22")
        top_row.pack(fill="x")

        self.current_step_var = tk.StringVar(value="Iniciando...")
        self.pct_var = tk.StringVar(value="0%")

        tk.Label(
            top_row,
            textvariable=self.current_step_var,
            font=("Sans", 12, "bold"),
            fg="#f1f5f9",
            bg="#181c22",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        tk.Label(
            top_row,
            textvariable=self.pct_var,
            font=("Sans", 13, "bold"),
            fg="#00e5ff",
            bg="#181c22",
            anchor="e",
        ).pack(side="right")

        self.sub_var = tk.StringVar(value="Preparando ambiente em /home/marcos/GTA6")
        tk.Label(
            card1,
            textvariable=self.sub_var,
            font=("Sans", 9),
            fg="#94a3b8",
            bg="#181c22",
            anchor="w",
        ).pack(fill="x", pady=(4, 10))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Cyan.Horizontal.TProgressbar",
            troughcolor="#0d1015",
            background="#00e5ff",
            bordercolor="#262c36",
            lightcolor="#00e5ff",
            darkcolor="#00b8d4",
            thickness=18,
        )
        self.progress = ttk.Progressbar(
            card1, style="Cyan.Horizontal.TProgressbar", mode="determinate", maximum=100
        )
        self.progress.pack(fill="x")

        # Steps checklist card
        tk.Label(
            self.root,
            text="ETAPAS DA INSTALAÇÃO LINUX:",
            font=("Sans", 9, "bold"),
            fg="#94a3b8",
            bg="#111418",
            anchor="w",
        ).pack(fill="x", padx=22, pady=(2, 4))

        card2 = tk.Frame(self.root, bg="#181c22", padx=16, pady=12, highlightbackground="#262c36", highlightthickness=1)
        card2.pack(fill="x", padx=20, pady=(0, 12))

        left_col = tk.Frame(card2, bg="#181c22")
        right_col = tk.Frame(card2, bg="#181c22")
        left_col.pack(side="left", fill="both", expand=True)
        right_col.pack(side="left", fill="both", expand=True)

        for idx, title in enumerate(STEPS):
            parent = left_col if idx < 4 else right_col
            row = tk.Frame(parent, bg="#181c22")
            row.pack(fill="x", pady=3)
            icon = tk.Label(row, text="○", font=("Sans", 10, "bold"), fg="#64748b", bg="#181c22", width=2)
            icon.pack(side="left")
            lbl = tk.Label(row, text=title, font=("Sans", 9), fg="#64748b", bg="#181c22", anchor="w")
            lbl.pack(side="left", fill="x")
            self.step_icons.append(icon)
            self.step_labels.append(lbl)

        # Live log box
        tk.Label(
            self.root,
            text="LOG DE ATIVIDADE EM TEMPO REAL:",
            font=("Sans", 9, "bold"),
            fg="#94a3b8",
            bg="#111418",
            anchor="w",
        ).pack(fill="x", padx=22, pady=(2, 4))

        log_frame = tk.Frame(self.root, bg="#0b0e13", highlightbackground="#262c36", highlightthickness=1)
        log_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        self.log_text = tk.Text(
            log_frame,
            bg="#0b0e13",
            fg="#cbd5e1",
            font=("Monospace", 9),
            relief="flat",
            wrap="word",
            state="disabled",
            padx=10,
            pady=8,
        )
        self.log_text.pack(fill="both", expand=True)

        # Footer
        footer = tk.Frame(self.root, bg="#111418", padx=22, pady=8)
        footer.pack(fill="x")
        tk.Label(
            footer,
            text="AMD Radeon RX 6750 XT • Mesa RADV 26.1.3 • RegataOS 26 • /home/marcos/GTA6/VIctory-xmem",
            font=("Sans", 8),
            fg="#64748b",
            bg="#111418",
            anchor="w",
        ).pack(side="left")

        self.close_btn = tk.Button(
            footer,
            text="Fechar",
            command=self.root.destroy,
            bg="#1e293b",
            fg="#e2e8f0",
            relief="flat",
            padx=14,
            pady=4,
            state="disabled",
        )
        self.close_btn.pack(side="right")

    def log(self, msg: str):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}\n"
        self.log_fp.write(line)

        def _append():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", line)
            self.log_text.see("end")
            self.log_text.configure(state="disabled")

        self.root.after(0, _append)

    def set_step(self, idx: int, pct: int, subtitle: str):
        def _upd():
            self.current_step_var.set(STEPS[idx])
            self.pct_var.set(f"{pct}%")
            self.sub_var.set(subtitle)
            self.progress["value"] = pct
            for i in range(len(STEPS)):
                if i < idx:
                    self.step_icons[i].configure(text="✓", fg="#22c55e")
                    self.step_labels[i].configure(fg="#22c55e", font=("Sans", 9))
                elif i == idx:
                    self.step_icons[i].configure(text="▶", fg="#00e5ff")
                    self.step_labels[i].configure(fg="#ffffff", font=("Sans", 9, "bold"))
                else:
                    self.step_icons[i].configure(text="○", fg="#64748b")
                    self.step_labels[i].configure(fg="#64748b", font=("Sans", 9))

        self.root.after(0, _upd)

    def mark_all_done(self, ok: bool, msg: str):
        def _upd():
            if ok:
                for i in range(len(STEPS)):
                    self.step_icons[i].configure(text="✓", fg="#22c55e")
                    self.step_labels[i].configure(fg="#22c55e", font=("Sans", 9))
                self.current_step_var.set("Setup Linux Concluído com Sucesso!")
                self.pct_var.set("100%")
                self.progress["value"] = 100
            else:
                self.current_step_var.set("Setup interrompido — verifique o log")
            self.sub_var.set(msg)
            self.close_btn.configure(state="normal", bg="#0284c7" if ok else "#dc2626")

        self.root.after(0, _upd)

    def run_cmd(self, cmd, cwd=None):
        self.log(f"$ {cmd}")
        p = subprocess.Popen(
            cmd,
            shell=True,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        for line in p.stdout:
            line = line.rstrip()
            if line:
                self.log(line)
        rc = p.wait()
        if rc != 0:
            raise RuntimeError(f"Comando falhou (exit {rc}): {cmd}")

    def _run_pipeline(self):
        try:
            # 1. Verificação
            self.set_step(0, 10, "Validando dump no NVMe JogosWin, git e flatpak...")
            if not (DUMP_DIR / "game_scarlett_master.exe").exists():
                raise RuntimeError(f"Dump não encontrado em {DUMP_DIR}")
            self.log(f"Dump OK: {DUMP_DIR}")
            self.run_cmd("git --version && flatpak --version")

            # 2. Backup dos saves do Windows
            self.set_step(1, 22, "Fazendo cópia de segurança dos saves do Windows...")
            BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            if (WIN_DATA_DIR / "saves").exists():
                shutil.copytree(WIN_DATA_DIR / "saves", BACKUP_DIR / "saves", dirs_exist_ok=True)
                self.log(f"Saves copiados para backup em {BACKUP_DIR / 'saves'}")
            if (WIN_DATA_DIR / "storage" / "settings" / "settings.xml").exists():
                (BACKUP_DIR / "storage" / "settings").mkdir(parents=True, exist_ok=True)
                shutil.copy2(
                    WIN_DATA_DIR / "storage" / "settings" / "settings.xml",
                    BACKUP_DIR / "storage" / "settings" / "settings.xml",
                )
                self.log("settings.xml do Windows copiado para backup.")

            # 3. Clone / Update VIctory-xmem
            self.set_step(2, 42, "Baixando lobomfz/VIctory-xmem em /home/marcos/GTA6/VIctory-xmem...")
            if (REPO_DIR / ".git").exists():
                self.log("Repositório já existe, atualizando com git pull...")
                self.run_cmd("git pull --ff-only", cwd=str(REPO_DIR))
            else:
                self.run_cmd(
                    f"git clone --depth 1 https://github.com/lobomfz/VIctory-xmem.git {REPO_DIR}"
                )

            # 4. Instalar Xmemlauncher (Flatpak)
            self.set_step(3, 65, "Instalando Xmemlauncher via Flatpak (escopo --user)...")
            install_launcher = REPO_DIR / "install-launcher.sh"
            if install_launcher.exists():
                self.run_cmd("bash ./install-launcher.sh", cwd=str(REPO_DIR))
            else:
                self.log("install-launcher.sh não encontrado; instalando bundle diretamente...")
                self.run_cmd(
                    "flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo"
                )
                self.run_cmd(
                    "curl -fsSL -o /tmp/xmemlauncher.flatpak https://github.com/lobomfz/VIctory-xmem/releases/download/xmemlauncher-latest/xmemlauncher-x86_64.flatpak && flatpak install --user -y /tmp/xmemlauncher.flatpak"
                )

            # 5. Migrar saves para VIctory-xmem
            self.set_step(4, 80, "Migrando saves do Windows para o diretório de dados Linux...")
            linux_data = REPO_DIR / "data" / "7952987A"
            linux_data.mkdir(parents=True, exist_ok=True)
            if (BACKUP_DIR / "saves").exists():
                shutil.copytree(BACKUP_DIR / "saves", linux_data / "saves", dirs_exist_ok=True)
                self.log(f"Saves migrados para {linux_data / 'saves'}")
            if (BACKUP_DIR / "storage" / "settings" / "settings.xml").exists():
                (linux_data / "storage" / "settings").mkdir(parents=True, exist_ok=True)
                shutil.copy2(
                    BACKUP_DIR / "storage" / "settings" / "settings.xml",
                    linux_data / "storage" / "settings" / "settings.xml",
                )
                self.log(f"settings.xml migrado para {linux_data / 'storage' / 'settings'}")

            # 6. Configuração inicial run.conf
            self.set_step(5, 92, "Gerando run.conf apontando para o dump no NVMe JogosWin...")
            run_conf = REPO_DIR / "run.conf"
            if not run_conf.exists():
                run_conf.write_text(
                    f'GAME_DIR="{DUMP_DIR}"\n'
                    f'VICTORY_DATA_DIR="{REPO_DIR / "data"}"\n'
                    f'VICTORY_OUTPUT="1920x1080"\n',
                    encoding="utf-8",
                )
                self.log(f"run.conf criado em {run_conf}")
            else:
                self.log(f"run.conf já existe em {run_conf} (preservado).")

            # 7. Conclusão
            self.set_step(6, 100, "Tudo pronto! Abra o Xmemlauncher no menu de aplicativos.")
            self.log("Instalação base finalizada! Os saves do Windows foram preservados e migrados.")
            self.log("Próximo passo: abrir Xmemlauncher (flatpak run io.github.tim_van_oudheusden.Xmemlauncher) para concluir o build do RADV/VIctory.")
            self.mark_all_done(True, "Saves preservados • VIctory-xmem e Xmemlauncher prontos em /home/marcos/GTA6/")
        except Exception as e:
            self.log(f"ERRO: {e}")
            self.mark_all_done(False, str(e))


if __name__ == "__main__":
    root = tk.Tk()
    ProgressApp(root)
    root.mainloop()
