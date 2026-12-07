import RPi.GPIO as GPIO
import time

LAT = 17   # HV1 -> J2 Pin 4 (Top-2)
EN = 27    # HV2 -> J2 Pin 3 (Bottom-2)
DATA = 22  # HV3 -> J2 Pin 5 (Bottom-3)
CLK = 23   # HV4 -> J2 Pin 9 (Bottom-5)

GPIO.setmode(GPIO.BCM)
for p in [LAT, EN, DATA, CLK]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def send_128(bits):
    GPIO.output(LAT, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        GPIO.output(CLK, GPIO.LOW)
    GPIO.output(LAT, GPIO.HIGH)

try:
    print("Bank 1 (First 64 bits = 1, Last 64 bits = 0)...")
    send_128([1]*64 + [0]*64)
    time.sleep(3.0)

    print("Bank 2 (First 64 bits = 0, Last 64 bits = 1)...")
    send_128([0]*64 + [1]*64)
    time.sleep(3.0)
finally:
    GPIO.cleanup()
