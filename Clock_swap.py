import time
from gpiozero import DigitalOutputDevice

p17 = DigitalOutputDevice(17, initial_value=True)
p23 = DigitalOutputDevice(23, initial_value=True)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)

print("1) Holding 27=0, pulsing 22 (80x)...")
p27.value = False
for _ in range(80):
    p22.off(); time.sleep(0.0005); p22.on(); time.sleep(0.0005)
time.sleep(2.5)

print("2) Holding 27=1, pulsing 22 (10x)...")
p27.value = True
for _ in range(10):
    p22.off(); time.sleep(0.0005); p22.on(); time.sleep(0.0005)
time.sleep(2.5)

print("3) Holding 22=0, pulsing 27 (80x)...")
p22.value = False
for _ in range(80):
    p27.off(); time.sleep(0.0005); p27.on(); time.sleep(0.0005)
time.sleep(2.5)

print("4) Holding 22=1, pulsing 27 (10x)...")
p22.value = True
for _ in range(10):
    p27.off(); time.sleep(0.0005); p27.on(); time.sleep(0.0005)
time.sleep(2.5)

print("Done!")
