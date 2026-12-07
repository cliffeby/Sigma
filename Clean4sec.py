import time
from gpiozero import DigitalOutputDevice

# Hold the known "Display ON" state from truth_table.py (State 6: 17=0, 27=1, 22=1, 23=0)
p17 = DigitalOutputDevice(17, initial_value=False)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)
p23 = DigitalOutputDevice(23, initial_value=False)

print("Board starts blank (State 6: 17=0, 27=1, 22=1, 23=0). Waiting 2s...")
time.sleep(2)

# Test 1: Set 17=1, pulse ONLY 23 (10 times)
print("1) Setting 17=1, pulsing ONLY 23 (10x)...")
p17.value = True
for _ in range(10):
    p23.on(); time.sleep(0.05); p23.off(); time.sleep(0.05)
p17.value = False
time.sleep(3)

# Test 2: Set 23=1, pulse ONLY 17 (10 times)
print("2) Setting 23=1, pulsing ONLY 17 (10x)...")
p23.value = True
for _ in range(10):
    p17.on(); time.sleep(0.05); p17.off(); time.sleep(0.05)
p23.value = False
time.sleep(3)

# Test 3: Set 17=1, pulse ONLY 22 (10 times)
print("3) Setting 17=1, pulsing ONLY 22 (10x)...")
p17.value = True
for _ in range(10):
    p22.off(); time.sleep(0.05); p22.on(); time.sleep(0.05)
p17.value = False
time.sleep(3)

# Test 4: Set 17=1, pulse ONLY 27 (10 times)
print("4) Setting 17=1, pulsing ONLY 27 (10x)...")
p17.value = True
for _ in range(10):
    p27.off(); time.sleep(0.05); p27.on(); time.sleep(0.05)
p17.value = False
time.sleep(3)

print("Done!")
