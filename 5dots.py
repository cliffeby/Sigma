import time
from gpiozero import DigitalOutputDevice

p17 = DigitalOutputDevice(17, initial_value=False)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)
p23 = DigitalOutputDevice(23, initial_value=False)

def clear_all():
    p17.value = False
    p23.value = False
    for _ in range(100):
        p22.off(); p22.on()
        p27.off(); p27.on()
        p23.off(); p23.on()
        p17.off(); p17.on()

clear_all()
print("1) Holding 17=1, pulsing 23 FIVE times (27=1, 22=1)...")
p17.value = True
for _ in range(5):
    p23.on(); time.sleep(0.01); p23.off(); time.sleep(0.01)
p17.value = False
time.sleep(3)

clear_all()
print("2) Holding 23=1, pulsing 17 FIVE times (27=1, 22=1)...")
p23.value = True
for _ in range(5):
    p17.on(); time.sleep(0.01); p17.off(); time.sleep(0.01)
p23.value = False
time.sleep(3)

clear_all()
print("3) Holding 17=1, pulsing 22 FIVE times (27=1, 23=0)...")
p17.value = True
for _ in range(5):
    p22.off(); time.sleep(0.01); p22.on(); time.sleep(0.01)
p17.value = False
time.sleep(3)

clear_all()
print("4) Holding 17=1, pulsing 27 FIVE times (22=1, 23=0)...")
p17.value = True
for _ in range(5):
    p27.off(); time.sleep(0.01); p27.on(); time.sleep(0.01)
p17.value = False
time.sleep(3)

print("Done!")
