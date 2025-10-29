# HC-SR04 on Raspberry Pi (quick start)

This repo contains a small Python script (`sensor.py`) to trigger and read an
HC-SR04 ultrasonic range sensor from a Raspberry Pi using BCM pin numbering.

Wiring (typical):

- HC-SR04 VCC -> Raspberry Pi 5V
- HC-SR04 GND -> Raspberry Pi GND
- HC-SR04 TRIG -> Raspberry Pi GPIO23 (BCM 23)  # configurable in CLI
- HC-SR04 ECHO -> Raspberry Pi GPIO24 (BCM 24)  # use a voltage divider!

Important: Many HC-SR04 modules are 5V on the ECHO pin. The Raspberry Pi's
GPIO pins are 3.3V tolerant only. Use a simple voltage divider (for example
2kΩ + 1kΩ) on the ECHO line to bring 5V down to ~3.3V before connecting to the
Pi. Alternatively, use a logic-level shifter.

See the PiHut tutorial this project references for diagrams and clear photos:
https://thepihut.com/blogs/raspberry-pi-tutorials/hc-sr04-ultrasonic-range-sensor-on-the-raspberry-pi

Usage
-----
Run on the Raspberry Pi (or in mock mode on non-Pi machines):

Example: continuous readings using default pins (TRIG=23, ECHO=24):

```bash
python3 sensor.py
```

Example: 10 readings, 0.5s between them, custom pins:

```bash
python3 sensor.py --trig 17 --echo 27 --count 10 --interval 0.5
```

Notes
-----
- The script will use `RPi.GPIO` if available. If `RPi.GPIO` cannot be
  imported (development on a laptop), the script runs a mock simulation and
  returns random distances so you can exercise the app logic without hardware.
- For production on a Raspberry Pi, ensure `RPi.GPIO` is installed and that
  wiring matches the pin numbers you pass to the script.

Safety
------
- Do not expose Raspberry Pi GPIO pins to >3.3V. Protect the ECHO pin.
