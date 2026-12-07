import RPi.GPIO as GPIO
import time

PIN4 = 17  # HV1 -> A2 (Top-2, Pin 4)
PIN3 = 27  # HV2 -> B2 (Bottom-2, Pin 3)
PIN5 = 22  # HV3 -> B3 (Bottom-3, Pin 5)
PIN9 = 23  # HV4 -> B5 (Bottom-5, Pin 9 - Clock)

GPIO.setmode(GPIO.BCM)
for p in [PIN4, PIN3, PIN5, PIN9]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def test_shift(data_pin, lat_pin, label):
    print(f"Testing {label}: Shifting 32 ON + 96 OFF...")
    GPIO.output(lat_pin, GPIO.LOW)
    for i in range(128):
        GPIO.output(data_pin, GPIO.HIGH if i < 32 else GPIO.LOW)
        GPIO.output(PIN9, GPIO.HIGH)
        time.sleep(0.0002)
        GPIO.output(PIN9, GPIO.LOW)
        time.sleep(0.0002)
    GPIO.output(lat_pin, GPIO.HIGH)
    time.sleep(3.0)

try:
    test_shift(PIN4, PIN5, "Case 1: Pin4=DATA, Pin5=LATCH")
    test_shift(PIN5, PIN4, "Case 2: Pin5=DATA, Pin4=LATCH")
finally:
    GPIO.cleanup()
