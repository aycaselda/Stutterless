
import math
import time
from collections import deque

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import serial

# True = Simulasyon
# False = Gercek ESP32
SIMULATION = True

PORT = "COM3"
BAUD_RATE = 115200

esp = None

if not SIMULATION:
    esp = serial.Serial(PORT, BAUD_RATE, timeout=0.1)

# Son 200 olcumu sakla
times = deque(maxlen=200)
abdomen_data = deque(maxlen=200)
chest_data = deque(maxlen=200)

start_time = time.monotonic()

fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)

line1, = ax1.plot([], [], label="Abdomen")
line2, = ax2.plot([], [], label="Chest")

ax1.set_ylabel("Abdomen")
ax2.set_ylabel("Chest")
ax2.set_xlabel("Time (seconds)")

ax1.grid(True)
ax2.grid(True)

def get_sensor_data():
    if SIMULATION:
        t = time.monotonic() - start_time

        # Nefes hareketini taklit et
        abdomen = 0.5 + 0.4 * math.sin(2 * math.pi * t / 4)
        chest = 0.5 + 0.15 * math.sin(2 * math.pi * t / 4)

        return abdomen, chest

    line = esp.readline().decode(
        "utf-8", errors="ignore"
    ).strip()

    try:
        abdomen, chest = map(int, line.split(","))
        return abdomen, chest
    except ValueError:
        return None

def update(frame):
    data = get_sensor_data()

    if data is None:
        return line1, line2

    abdomen, chest = data
    t = time.monotonic() - start_time

    times.append(t)
    abdomen_data.append(abdomen)
    chest_data.append(chest)

    line1.set_data(times, abdomen_data)
    line2.set_data(times, chest_data)

    for ax in (ax1, ax2):
        ax.set_xlim(max(0, t - 20), max(20, t))
        ax.relim()
        ax.autoscale_view(scalex=False, scaley=True)

    return line1, line2

animation = FuncAnimation(
    fig, update, interval=100,
    cache_frame_data=False
)

plt.tight_layout()

try:
    plt.show()
finally:
    if esp is not None:
        esp.close()
