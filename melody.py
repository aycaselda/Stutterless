"""The second Stutterless exercise and its bundled Turkish audio prompts."""

from pathlib import Path
import tkinter as tk
from tkinter import ttk
import winsound


AUDIO = Path(__file__).resolve().parent / "audio"
STORIES = (
    ("Küçük tilki kapıyı açtı.", "Sen kapıyı açınca kimi görmek isterdin?"),
    ("Minik kuş mavi dala kondu.", "Sen bir kuş olsaydın nereye uçardın?"),
    ("Ada bahçede bir yıldız buldu.", "Sen bahçede ne bulmak isterdin?"),
)
STAGES = (
    ("Melodiyle söyle", "Ezgiyi dinle. İstersen aynı ezgiyle eşlik et."),
    ("Konuşmaya yaklaş", "Daha hafif ezgiyi dinle. İstersen cümleyi tekrarla."),
    ("Günlük konuşmayla söyle", "Cümleyi konuşma tonunda dinle. Hazır olunca söyleyebilirsin."),
    ("Kendi cümleni kur", "İstersen soruya kendi cümlenle cevap ver."),
)


def melody_screen(root, show_home):
    bg = "#f5f2e9"
    ink = "#223c43"
    shell = tk.Frame(root, bg=bg, padx=24, pady=22)
    shell.pack()
    story = stage = 0

    def stop_audio():
        winsound.PlaySound(None, 0)

    def go_home():
        stop_audio()
        shell.destroy()
        show_home()

    header = tk.Frame(shell, bg=bg)
    header.pack(fill="x")
    ttk.Button(header, text="Ana sayfa", command=go_home).pack(side="left")
    progress = tk.StringVar()
    tk.Label(header, textvariable=progress, bg=bg, fg=ink,
             font=("Segoe UI", 11)).pack(side="right")
    tk.Label(shell, text="Melodiden Konuşmaya", font=("Segoe UI", 26, "bold"),
             bg=bg, fg=ink).pack(anchor="w", pady=(18, 12))

    card = tk.Frame(shell, bg="#e4e5f7", width=640, height=240)
    card.pack()
    card.pack_propagate(False)
    title, prompt, directions, status = (tk.StringVar() for _ in range(4))
    for variable, font, padding in (
        (title, ("Segoe UI", 13, "bold"), (26, 14)),
        (prompt, ("Segoe UI", 23, "bold"), (0, 12)),
        (directions, ("Segoe UI", 11), (0, 10)),
    ):
        tk.Label(card, textvariable=variable, font=font, bg=card["bg"], fg=ink,
                 wraplength=575, justify="center").pack(pady=padding)

    controls = tk.Frame(shell, bg=bg)
    controls.pack(fill="x", pady=(14, 0))

    def listen():
        try:
            clip = AUDIO / f"{story + 1}-{stage + 1}.wav"
            winsound.PlaySound(str(clip), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except (RuntimeError, OSError):
            status.set("Ses açılamadı. audio klasörünün oyunla aynı yerde olduğunu kontrol et.")
        else:
            status.set("")
            listen_button.configure(text="Tekrar dinle")

    def back():
        nonlocal story, stage
        if story == len(STORIES) or stage == 0:
            story -= 1
            stage = len(STAGES) - 1
        else:
            stage -= 1
        render()

    def advance():
        nonlocal story, stage
        if story == len(STORIES):
            story = stage = 0
        elif stage == len(STAGES) - 1:
            story += 1
            stage = 0
        else:
            stage += 1
        render()

    def render():
        stop_audio()
        status.set("")
        if story == len(STORIES):
            progress.set(f"{len(STORIES)} / {len(STORIES)} cümle")
            title.set("Alıştırma tamamlandı")
            prompt.set("Üç hikâye cümlesini bitirdin.")
            directions.set("İstersen en baştan tekrar oynayabilirsin.")
            listen_button.configure(state="disabled", text="Dinle")
            next_button.configure(text="Yeniden başlat")
        else:
            progress.set(f"Cümle {story + 1} / {len(STORIES)}   ·   Aşama {stage + 1} / {len(STAGES)}")
            heading, instruction = STAGES[stage]
            title.set(heading)
            prompt.set(STORIES[story][int(stage == len(STAGES) - 1)])
            directions.set(instruction)
            listen_button.configure(state="normal" if stage < 3 else "disabled", text="Dinle")
            next_button.configure(text="Tamamla" if (story, stage) == (len(STORIES) - 1, len(STAGES) - 1) else "Devam")
        back_button.configure(state="disabled" if (story, stage) == (0, 0) else "normal")

    back_button = ttk.Button(controls, text="Geri", command=back)
    back_button.pack(side="left")
    listen_button = ttk.Button(controls, text="Dinle", command=listen)
    listen_button.pack(side="left", padx=8)
    next_button = ttk.Button(controls, text="Devam", command=advance)
    next_button.pack(side="right")
    tk.Label(shell, textvariable=status, fg="#8f2727", bg=bg,
             font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 0))
    render()
