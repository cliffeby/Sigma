import time
from gpiozero import DigitalOutputDevice

# Hold 27=1 and 22=1 (the proven "Display ON" state from truth_table.py!)
p17 = DigitalOutputDevice(17, initial_value=True)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)
p23 = DigitalOutputDevice(23, initial_value=True)

def fill_blank_with_ones():
    # Clock 100 ONEs into every line so screen goes completely BLANK
    p17.value = True
    p23.value = True
    for _ in range(100):
        p27.off(); p27.on()
        p22.off(); p22.on()
        p23.off(); p23.on()
        p17.off(); p17.on()

fill_blank_with_ones()
print("1) Screen should be BLANK now. Testing GPIO 17=0 while pulsing GPIO 23 (5x)...")
p17.value = False
for _ in range(5):
    p23.off(); time.sleep(0.01); p23.on(); time.sleep(0.01)
p17.value = True
time.sleep(3)

fill_blank_with_ones()
print("2) Testing GPIO 23=0 while pulsing GPIO 17 (5x)...")
p23.value = False
for _ in range(5):
    p17.off(); time.sleep(0.01); p17.on(); time.sleep(0.01)
p23.value = True
time.sleep(3)

fill_blank_with_ones()
print("3) Testing GPIO 17=0 while pulsing GPIO 22 (5x)...")
p17.value = False
for _ in range(5):
    p22.off(); time.sleep(0.01); p22.on(); time.sleep(0.01)
p17.value = True
time.sleep(3)

fill_blank_with_ones()
print("4) Testing GPIO 23=0 while pulsing GPIO 22 (5x)...")
p23.value = False
for _ in range(5):
    p22.off(); time.sleep(0.01); p22.on(); time.sleep(0.01)
p23.value = True
time.sleep(3)

print("Done! Blanking...")
p27.off()
p22.off()
