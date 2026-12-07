import RPi.GPIO as GPIO
import time

EN = 17    # HV1 -> J2 Pin 4 (Top-2)    = ENABLE (Stays HIGH)
CLK = 27   # HV2 -> J2 Pin 3 (Bottom-2) = CLOCK
LAT = 22   # HV3 -> J2 Pin 5 (Bottom-3) = LATCH
DATA = 23  # HV4 -> J2 Pin 9 (Bottom-5) = SERIAL DATA (Was pulsing 1s earlier!)

GPIO.setmode(GPIO.BCM)
for p in [EN, CLK, LAT, DATA]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def send_128(bits):
    GPIO.output(LAT, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(LAT, GPIO.HIGH)

try:
    print("Clearing with DATA=GPIO 23 (J2 Pin 9)...")
    send_128([0] * 128)
    time.sleep(2.0)
    print("Lighting first 16 bits...")
    send_128([1]*16 + [0]*112)
    time.sleep(2.0)
finally:
    GPIO.cleanup()
