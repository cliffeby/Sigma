import time
from gpiozero import DigitalOutputDevice

# Toggle 17 and 23 slowly (1 Hz) so you can measure HV1 & HV4 with a multimeter,
# while pulsing 22 and 27 as clock/latch
p17 = DigitalOutputDevice(17, initial_value=False)
p23 = DigitalOutputDevice(23, initial_value=False)
p27 = DigitalOutputDevice(27, initial_value=True)
p22 = DigitalOutputDevice(22, initial_value=True)

print("Toggling GPIO 17 & 23 LOW (0V) while clocking 22 & 27...")
try:
    while True:
        p17.value = False
        p23.value = False
        print("17=LOW, 23=LOW (Check HV1 & HV4 = 0V; display should clear if connected!)")
        for _ in range(80):
            p22.off(); p22.on()
            p27.off(); p27.on()
        time.sleep(2)

        p17.value = True
        p23.value = True
        print("17=HIGH, 23=HIGH (Check HV1 & HV4 = 5V; display should light yellow!)")
        for _ in range(80):
            p22.off(); p22.on()
            p27.off(); p27.on()
        time.sleep(2)
except KeyboardInterrupt:
    pass
