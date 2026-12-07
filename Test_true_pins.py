import time
from gpiozero import DigitalOutputDevice

# CORRECTED MAPPING from your verify_shifter1 test:
oe  = DigitalOutputDevice(27, initial_value=True)   # GPIO 27 (J2 Pin 3) = Master Enable (HIGH = ON)
stb = DigitalOutputDevice(22, initial_value=False)  # GPIO 22 (J2 Pin 5) = Latch (PULSE HIGH to latch)
sin = DigitalOutputDevice(17, initial_value=False)  # GPIO 17 (J2 Pin 4) = Serial Data
clk = DigitalOutputDevice(23, initial_value=False)  # GPIO 23 (J2 Pin 7) = Serial Clock

def shift_and_latch(bits):
    for b in bits:
        sin.value = bool(b)
        clk.on()
        time.sleep(0.00001)
        clk.off()
    # Pulse STB HIGH to latch data into TB62705CF
    stb.on()
    time.sleep(0.00001)
    stb.off()

try:
    print("Pattern 1: Alternating 1, 0, 1, 0... (should light every other LED)")
    shift_and_latch([1, 0] * 40)
    time.sleep(3)

    print("Pattern 2: First 40 ON, last 40 OFF (half the strip lit)")
    shift_and_latch([1] * 40 + [0] * 40)
    time.sleep(3)

    print("Pattern 3: First 40 OFF, last 40 ON (other half lit)")
    shift_and_latch([0] * 40 + [1] * 40)
    time.sleep(3)

except KeyboardInterrupt:
    pass
finally:
    oe.off()
