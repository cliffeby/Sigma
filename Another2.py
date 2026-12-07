import time
from gpiozero import DigitalOutputDevice

oe  = DigitalOutputDevice(17, initial_value=True)   # J2 Pin 4 = HIGH
stb = DigitalOutputDevice(27, initial_value=True)   # J2 Pin 3 = HIGH (transparent!)
sin = DigitalOutputDevice(22, initial_value=False)  # J2 Pin 5 = Serial Data
clk = DigitalOutputDevice(23, initial_value=False)  # J2 Pin 7 = Serial Clock

# Shift your exact R, R, _, G, Y, Y, G, _ pattern (80 bits)
# Each module = 5 Red bits + 5 Green bits
R = [1]*5 + [0]*5
G = [0]*5 + [1]*5
Y = [1]*5 + [1]*5
_ = [0]*5 + [0]*5

pattern = R + R + _ + G + Y + Y + G + _

for bit in pattern:
    sin.value = bool(bit)
    clk.on()
    clk.off()

print("Holding R, R, _, G, Y, Y, G, _ live for 5 seconds...")
time.sleep(5)
