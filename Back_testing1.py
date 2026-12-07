import time
from gpiozero import DigitalOutputDevice

# Pin definitions
oe  = DigitalOutputDevice(17, initial_value=True)   # Hold HIGH (ON) just like verified test
stb = DigitalOutputDevice(27, initial_value=False)
sin = DigitalOutputDevice(22, initial_value=False)
clk = DigitalOutputDevice(23, initial_value=False)

a0  = DigitalOutputDevice(5,  initial_value=True)
a1  = DigitalOutputDevice(6,  initial_value=True)
a2  = DigitalOutputDevice(13, initial_value=True)   # Start HIGH like your direct +5V tie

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

# Shift a solid pattern of 80 ON bits so EVERY column lights up
print("Shifting 80 ON bits (all Red + Green columns ON)...")
shift_pattern([1] * 80)

try:
    # Test all 8 combinations of (A2, A1, A0) slowly (2 seconds each)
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
