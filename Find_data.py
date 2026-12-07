import RPi.GPIO as GPIO
import time

TEST_DATA = 17  # HV1 -> Touch to J2 Pin 2, then Pin 4, Pin 7, Pin 10
ROW_EN = 27     # HV2 -> J2 Pin 3 (Keep HIGH so Line 3 stays on)
ROW_A1 = 22     # HV3 -> J2 Pin 5 (HIGH = Line 3, LOW = Line 1)
CLK = 23        # HV4 -> J2 Pin 9 (Clock)

GPIO.setmode(GPIO.BCM)
for p in [TEST_DATA, ROW_EN, ROW_A1, CLK]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

try:
    print("Touch HV1 (GPIO 17) to J2 Pin 2, 4, 7, or 10. Watching for Line 3 pixels to change...")
    bit = 0
    while True:
        # Shift alternating 0s and 1s while pulsing CLK on J2-Pin9
        bit ^= 1
        GPIO.output(TEST_DATA, bit)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.002)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.002)
except KeyboardInterrupt:
    GPIO.cleanup()
