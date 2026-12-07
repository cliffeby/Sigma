import time
from gpiozero import DigitalOutputDevice

# OE is ACTIVE-LOW: False = Display ON, True = Display BLANKED
oe  = DigitalOutputDevice(17, initial_value=False)  # Start LOW = ON!
stb = DigitalOutputDevice(27, initial_value=False)
sin = DigitalOutputDevice(22, initial_value=False)
clk = DigitalOutputDevice(23, initial_value=False)

a0  = DigitalOutputDevice(5,  initial_value=False)
a1  = DigitalOutputDevice(6,  initial_value=False)
a2  = DigitalOutputDevice(13, initial_value=False)

def shift_pattern(bits):
    for b in bits:
        sin.value = bool(b)
        clk.on()
        time.sleep(0.00001)
        clk.off()
    # Latch LOW -> HIGH
    stb.off()
    time.sleep(0.00001)
    stb.on()
    time.sleep(0.00001)
    stb.off()

# Shift a alternating pattern (every 2nd bit ON) to avoid max current sag
print("Shifting 80-bit test pattern with OE = LOW (Active)...")
shift_pattern([1, 0] * 40)

try:
    for val in range(8):
        bit_a0 = (val >> 0) & 1
        bit_a1 = (val >> 1) & 1
        bit_a2 = (val >> 2) & 1

        a0.value = bool(bit_a0)
        a1.value = bool(bit_a1)
        a2.value = bool(bit_a2)

        print(f"Testing A2={bit_a2}, A1={bit_a1}, A0={bit_a0} (Decimal {val}) -> Look at display...")
        time.sleep(2.5)

except KeyboardInterrupt:
    print("\nExiting test.")

