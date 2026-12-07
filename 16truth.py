import time
from gpiozero import DigitalOutputDevice

# Put 1s into the shift register first by pulsing 23 while 17 is HIGH, and pulsing 22 & 27
p17 = DigitalOutputDevice(17, initial_value=True)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)
p23 = DigitalOutputDevice(23, initial_value=True)

print("Testing all 16 combinations of (GPIO 17, 27, 22, 23) — 1.5s each...")

try:
    for state in range(16):
        b17 = (state >> 3) & 1
        b27 = (state >> 2) & 1
        b22 = (state >> 1) & 1
        b23 = (state >> 0) & 1

        p17.value = bool(b17)
        p27.value = bool(b27)
        p22.value = bool(b22)
        p23.value = bool(b23)

        print(f"State {state:2d}: GPIO17={b17}, GPIO27={b27}, GPIO22={b22}, GPIO23={b23}")
        time.sleep(1.5)

except KeyboardInterrupt:
    print("\nStopped.")
