# Stutterless

**Stutterless** is an integrated hardware and desktop biofeedback application designed around breathing and speech fluency exercises.

## Features & Modules

* **Breathing Balloon (`breathing_balloon.py`):** Provides breath-control practice through real-time visual feedback.
* **Melody to Speech (`melody.py`):** Focuses on rhythmic and melodic speaking exercises.
* **Sensor & Graph Visualization (`sensor_graph.py`):** Reads and plots data transmitted over USB serial at 115200 baud from chest and abdominal load-cell belts via an ESP32 and HX711 (24-bit ADC).

## Hardware & Technologies

* **Software & UI:** Python, PyQt
* **Hardware & Communication:** ESP32, HX711 (24-bit ADC), chest and abdominal load-cell belts, USB Serial Communication (115200 baud)

