import time
from gpiozero import DigitalOutputDevice

p17 = DigitalOutputDevice(17, initial_value=False)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)
p23 = DigitalOutputDevice(23, initial_value=False)

# Test A: Assume GPIO 17 = SIN, GPIO 23 = CLK (keep 27=1, 22=1 so display is live!)
print("Test A: Shifting 80 ON bits using GPIO 17 = SIN, GPIO 23 = CLK...")
p17.value = True
for _ in range(80):
    p23.on()
    time.sleep(0.0001)
    p23.off()
    time.sleep(0.0001)

print("-> Did the ENTIRE row light up solid? Waiting 3 seconds...")
time.sleep(3)

# Clear back to 0s
p17.value = False
for _ in range(80):
    p23.on()
    time.sleep(0.0001)
    p23.off()
    time.sleep(0.0001)

time.sleep(1)

# Test B: Assume GPIO 23 = SIN, GPIO 17 = CLK
print("Test B: Shifting 80 ON bits using GPIO 23 = SIN, GPIO 17 = CLK...")
p23.value = True
for _ in range(80):
    p17.on()
    time.sleep(0.0001)
    p17.off()
    time.sleep(0.0001)

print("-> Or did Test B light up the entire row solid? Waiting 3 seconds...")
time.sleep(3)

# Clean blank before exit
p27.off()
p22.off()
