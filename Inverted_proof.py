import time
from gpiozero import DigitalOutputDevice

p17 = DigitalOutputDevice(17, initial_value=True)   # 1 = OFF (inverted data!)
p23 = DigitalOutputDevice(23, initial_value=False)  # CLK
p27 = DigitalOutputDevice(27, initial_value=True)   # Enable/Latch = 1
p22 = DigitalOutputDevice(22, initial_value=True)   # Enable/Latch = 1

def shift_bits(bit_list):
    for b in bit_list:
        # Invert logic: b=1 (LED ON) -> GPIO=0; b=0 (LED OFF) -> GPIO=1
        p17.value = not bool(b)
        p23.on()
        time.sleep(0.0001)
        p23.off()
        time.sleep(0.0001)

print("1) Clearing entire row to OFF (80 zeros)...")
shift_bits([0] * 80)
time.sleep(2)

print("2) Shifting 10 ON bits (LEDs ON)...")
shift_bits([1] * 10)
time.sleep(3)

print("3) Shifting alternating ON/OFF pattern across all 80 bits...")
shift_bits([1, 0] * 40)
time.sleep(3)

print("4) Clearing back to OFF...")
shift_bits([0] * 80)
