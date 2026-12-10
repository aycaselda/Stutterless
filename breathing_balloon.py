import argparse
import math
import time
import tkinter as tk
from tkinter import ttk

from melodi import melody_screen


TARGET = 5
HIGH = 0.72
LOW = 0.28
TICK_MS = 25


def main():
    parser = argparse.ArgumentParser(description="Stutterless · Nefes Balonu")
    parser.add_argument("--port", help="ESP32 seri portu, örneğin COM5")
    parser.add_argument("--list-ports", action="store_true", help="Seri portları listele")
    args = parser.parse_args()

    port = None
    if args.port or args.list_ports:
        try:
            import serial
            from serial.tools import list_ports
        except ImportError:
            parser.exit(1, "Seri port için python -m pip install pyserial çalıştır.\n")
        if args.list_ports:
            for item in list_ports.comports():
                print(f"{item.device}: {item.description}")
            return
        try:
            port = serial.Serial(args.port, 115200, timeout=0)
        except (serial.SerialException, OSError) as error:
            parser.exit(1, f"{args.port} açılamadı: {error}\n")

    try:
        play(port, args.port)
    finally:
        if port:
            port.close()


def play(port, port_name):
    root = tk.Tk()
    root.title("Stutterless")
    root.resizable(False, False)
    root.configure(bg="#f5f2e9")

    def open_balloon():
        home.destroy()
        balloon_screen(root, port, port_name, show_home)

    def open_melody():
        home.destroy()
        melody_screen(root, show_home)

    def show_home():
        nonlocal home
        home = tk.Frame(root, bg="#f5f2e9", padx=24, pady=22)
        home.pack()
        tk.Label(home, text="Stutterless", font=("Segoe UI", 30, "bold"),
                 bg="#f5f2e9", fg="#223c43").pack(anchor="w")
        tk.Label(home, text="Alıştırmalar", font=("Segoe UI", 14),
                 bg="#f5f2e9", fg="#405c65").pack(anchor="w", pady=(0, 16))

        cards = tk.Frame(home, bg="#f5f2e9")
        cards.pack()
        games = (
            ("Nefes Balonu", "Balonu şişir ve beş turu tamamla.", open_balloon),
            ("Melodiden Konuşmaya", "Bir cümleyi ezgiden konuşmaya taşı.", open_melody),
            ("Alıştırma 3", "Yakında", None),
            ("Alıştırma 4", "Yakında", None),
        )
        for index, (title, description, open_game) in enumerate(games):
            card = tk.Frame(cards, width=312, height=156,
                            bg="#dceded" if open_game else "#ebe9e0")
            card.grid(row=index // 2, column=index % 2, padx=4, pady=4, sticky="nsew")
            card.pack_propagate(False)
            tk.Label(card, text=title,
                     font=("Segoe UI", 17, "bold"), bg=card["bg"],
                     fg="#223c43").pack(anchor="w", padx=16, pady=(14, 3))
            if open_game:
                tk.Label(card, text=description,
                         font=("Segoe UI", 10), bg=card["bg"],
                         fg="#405c65").pack(anchor="w", padx=16)
                ttk.Button(card, text="Alıştırmaya başla",
                           command=open_game).pack(anchor="w", padx=16, pady=10)
            else:
                tk.Label(card, text=description, font=("Segoe UI", 10),
                         bg=card["bg"], fg="#405c65").pack(anchor="w", padx=16)

    home = None
    show_home()
    root.mainloop()


def balloon_screen(root, port, port_name, show_home):
    shell = tk.Frame(root, bg="#f5f2e9", padx=24, pady=18)
    shell.pack()
    tk.Label(shell, text="Nefes Balonu", font=("Segoe UI", 25, "bold"),
             bg="#f5f2e9", fg="#223c43").pack(anchor="w")
    mode = tk.StringVar(value=f"ESP32 · {port_name}" if port else "Klavye modu")
    tk.Label(shell, textvariable=mode, font=("Segoe UI", 11),
             bg="#f5f2e9", fg="#405c65").pack(anchor="w", pady=(0, 10))

    canvas = tk.Canvas(shell, width=640, height=352, bg="#dceded", highlightthickness=0)
    canvas.pack()
    for x, y in [(50, 94), (500, 76), (420, 162)]:
        canvas.create_oval(x, y, x + 90, y + 26, fill="#f7faf4", outline="")
        canvas.create_oval(x + 22, y - 17, x + 64, y + 20, fill="#f7faf4", outline="")
    canvas.create_oval(-145, 285, 470, 460, fill="#bad8bd", outline="")
    canvas.create_oval(248, 303, 770, 436, fill="#a5cab1", outline="")
    cord = canvas.create_line(320, 168, 320, 265, fill="#405c65", width=2, smooth=True)
    balloon = canvas.create_oval(0, 0, 0, 0, fill="#e87766", outline="#a83e39", width=2)
    gloss = canvas.create_oval(0, 0, 0, 0, fill="#fac1a7", outline="")
    canvas.create_rectangle(140, 324, 500, 333, fill="#f5faf3", outline="")
    meter = canvas.create_rectangle(140, 324, 140, 333, fill="#34776d", outline="")

    cue = tk.StringVar()
    score = tk.StringVar()
    details = tk.StringVar()
    tk.Label(shell, textvariable=cue, font=("Segoe UI", 14, "bold"),
             fg="#223c43", bg="#f5f2e9").pack(pady=(10, 0))
    tk.Label(shell, textvariable=score, font=("Segoe UI", 11),
             fg="#405c65", bg="#f5f2e9").pack(pady=(2, 0))
    tk.Label(shell, textvariable=details, font=("Segoe UI", 10),
             fg="#405c65", bg="#f5f2e9").pack(pady=(2, 8))
    buttons = tk.Frame(shell, bg="#f5f2e9")
    buttons.pack()

    demo = False
    held = False
    cycles = 0
    release_phase = False
    level = 0.0
    start = previous = time.monotonic()
    pending = bytearray()
    baseline = None
    span = 0
    last_sample = None

    def reset():
        nonlocal held, cycles, release_phase, level, start, previous
        nonlocal baseline, span, last_sample
        held, cycles, release_phase, level = False, 0, False, 0.0
        start = previous = time.monotonic()
        baseline, span, last_sample = None, 0, None
        root.focus_set()

    def toggle_demo():
        nonlocal demo
        demo = not demo
        mode.set("Otomatik demo · Simülasyon" if demo else "Klavye modu")
        demo_button.configure(text="Klavyeye dön" if demo else "Otomatik demo")
        reset()

    def set_held(value):
        nonlocal held
        held = value

    def go_home():
        for event in ("<KeyPress-space>", "<KeyRelease-space>", "<FocusOut>"):
            root.unbind(event)
        root.after_cancel(tick_job)
        shell.destroy()
        show_home()

    ttk.Button(buttons, text="Ana sayfa", command=go_home).pack(side="left", padx=4)
    ttk.Button(buttons, text="Yeniden başlat", command=reset).pack(side="left", padx=4)
    if not port:
        demo_button = ttk.Button(buttons, text="Otomatik demo", command=toggle_demo)
        demo_button.pack(side="left", padx=4)
    root.bind("<KeyPress-space>", lambda event: set_held(True))
    root.bind("<KeyRelease-space>", lambda event: set_held(False))
    root.bind("<FocusOut>", lambda event: set_held(False))
    reset()

    def read_sensor(now):
        nonlocal baseline, span, last_sample, level
        try:
            pending.extend(port.read(4096))
        except OSError:
            details.set("ESP32 bağlantısı kesildi. Kabloyu kontrol edip oyunu yeniden aç.")
            return False
        lines = pending.split(b"\n")
        pending[:] = lines.pop()[-128:]
        for raw in lines:
            try:
                abdomen, chest = map(int, raw.strip().split(b","))
            except ValueError:
                continue
            if baseline is None:
                baseline = abdomen
            change = abs(abdomen - baseline)
            span = max(span, change)
            if span:
                level += 0.18 * (change / span - level)
            last_sample = now
            details.set(f"Karın {abdomen}   ·   Göğüs {chest}")
        if last_sample is None or now - last_sample > 2:
            details.set("Karın,göğüs biçiminde sensör verisi bekleniyor.")
            return False
        return True

    def tick():
        nonlocal previous, level, cycles, release_phase, tick_job
        now = time.monotonic()
        dt, previous = min(now - previous, 0.1), now
        ready = True
        if port:
            if cycles < TARGET:
                ready = read_sensor(now)
        elif demo:
            details.set("Balon, üretilen örnek veriye göre şişip küçülür.")
            if cycles < TARGET:
                level = (1 - math.cos(2 * math.pi * (now - start) / 3.4)) / 2
        else:
            details.set("Boşluk tuşuna basılı tutarak balonu şişir, bırakarak küçült.")
            if cycles < TARGET:
                level = min(1.0, level + dt / 1.2) if held else max(0.0, level - dt / 1.0)

        if ready and cycles < TARGET:
            if release_phase and level <= LOW:
                cycles += 1
                release_phase = False
            elif not release_phase and level >= HIGH:
                release_phase = True

        score.set(f"Tamamlanan tur  {cycles} / {TARGET}")
        if cycles == TARGET:
            cue.set("Tebrikler, beş turu tamamladın!")
        elif not ready:
            cue.set("Sensör bağlantısı bekleniyor")
        elif release_phase:
            cue.set("Şimdi balonu küçült" if port or demo else "Şimdi boşluk tuşunu bırak")
        else:
            cue.set("Balonu şişir" if port or demo else "Boşluk tuşuna basılı tut")

        radius = 27 + 53 * level
        cx, cy = 320, 156
        canvas.coords(balloon, cx - radius, cy - radius, cx + radius, cy + radius)
        canvas.coords(gloss, cx - radius * .65, cy - radius * .63,
                      cx - radius * .34, cy - radius * .19)
        canvas.coords(cord, cx, cy + radius, cx + 16, cy + radius + 25,
                      cx - 1, cy + radius + 43)
        canvas.coords(meter, 140, 324, 140 + 360 * level, 333)
        tick_job = root.after(TICK_MS, tick)

    tick_job = None
    tick()


if __name__ == "__main__":
    main()




