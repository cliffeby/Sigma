import time
from gpiozero import DigitalOutputDevice

# Keep 27=1 and 22=1 so the display stays ON and transparent!
p17 = DigitalOutputDevice(17, initial_value=False)
p23 = DigitalOutputDevice(23, initial_value=False)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)

print("1) Holding 23=0 (SIN=0), pulsing 17 (CLK) 80 times...")
p23.value = False
for _ in range(80):
    p17.on(); time.sleep(0.0005); p17.off(); time.sleep(0.0005)
time.sleep(2.5)

print("2) Holding 17=0 and 23=0, pulsing 22 (CLK) 80 times...")
p17.value = False
p23.value = False
for _ in range(80):
    p22.off(); time.sleep(0.0005); p22.on(); time.sleep(0.0005)
time.sleep(2.5)

print("3) Holding 17=0 and 23=0, pulsing 27 (CLK) 80 times...")
for _ in range(80):
    p27.off(); time.sleep(0.0005); p27.on(); time.sleep(0.0005)
time.sleep(2.5)

print("Done!")
