import time
from gpiozero import DigitalOutputDevice

# Start blank: 17=0, 23=0, 27=1, 22=1
p17 = DigitalOutputDevice(17, initial_value=False)
p23 = DigitalOutputDevice(23, initial_value=False)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)

print("1) Testing GPIO 22 as CLK with GPIO 17=1, GPIO 23=0 (5 pulses)...")
p17.value = True
p23.value = False
for _ in range(5):
    p22.off(); time.sleep(0.05); p22.on(); time.sleep(0.05)
p17.value = False
time.sleep(3)

print("2) Now pulsing GPIO 22 with GPIO 17=0, GPIO 23=1 (5 pulses)...")
p17.value = False
p23.value = True
for _ in range(5):
    p22.off(); time.sleep(0.05); p22.on(); time.sleep(0.05)
p23.value = False
time.sleep(3)

print("3) Testing GPIO 27 as CLK with GPIO 17=1, GPIO 23=0 (5 pulses)...")
p17.value = True
p23.value = False
for _ in range(5):
    p27.off(); time.sleep(0.05); p27.on(); time.sleep(0.05)
p17.value = False
time.sleep(3)

print("4) Testing GPIO 27 as OE (holding 27=0 for 2s -> should blank cleanly without shifting)...")
p27.off()
time.sleep(2)
p27.on()
time.sleep(2)

print("Done!")
