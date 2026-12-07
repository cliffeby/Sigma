import time
from gpiozero import DigitalOutputDevice, DigitalInputDevice

# Verified working pins on Shifter #1
oe  = DigitalOutputDevice(17, initial_value=True)   # HIGH = ON (verified)
stb = DigitalOutputDevice(27, initial_value=False)
sin = DigitalOutputDevice(22, initial_value=False)
clk = DigitalOutputDevice(23, initial_value=False)

def shift_stripes():
    # Shift recognizable pattern: 40 ON bits, 40 OFF bits
    bits = [1]*40 + [0]*40
    for b in bits:
        sin.value = bool(b)
        clk.on()
        clk.off()
    stb.on()
    stb.off()

shift_stripes()

print("STEP 1: A2 = HIGH (GPIO 13), A0 & A1 floating (like your verified test)...")
a2 = DigitalOutputDevice(13, initial_value=True)
a0 = DigitalInputDevice(5)   # Floating / Hi-Z
a1 = DigitalInputDevice(6)   # Floating / Hi-Z
time.sleep(3)

print("STEP 2: Driving A0 = HIGH, A1 = HIGH...")
a0.close()
a1.close()
a0 = DigitalOutputDevice(5, initial_value=True)
a1 = DigitalOutputDevice(6, initial_value=True)
time.sleep(3)

print("STEP 3: Driving A0 = LOW, A1 = HIGH...")
a0.value = False
time.sleep(3)

print("STEP 4: Driving A0 = HIGH, A1 = LOW...")
a0.value = True
a1.value = False
time.sleep(3)

print("STEP 5: Driving A0 = LOW, A1 = LOW...")
a0.value = False
time.sleep(3)

print("Done! Holding display state until Ctrl+C...")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    oe.off()
