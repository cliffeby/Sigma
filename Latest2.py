import RPi.GPIO as GPIO
import time

DATA = 17  # HV1 -> J2 Pin 4 (Top-2)    = SERIAL DATA
CLK = 27   # HV2 -> J2 Pin 3 (Bottom-2) = SERIAL CLOCK
LAT = 22   # HV3 -> J2 Pin 5 (Bottom-3) = LATCH
EN = 23    # HV4 -> J2 Pin 9 (Bottom-5) = MASTER ENABLE (Stays HIGH!)

GPIO.setmode(GPIO.BCM)
for p in [DATA, CLK, LAT, EN]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

def send_128(bits):
    GPIO.output(LAT, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(LAT, GPIO.HIGH)
    time.sleep(0.0002)
    GPIO.output(LAT, GPIO.LOW)

try:
    GPIO.output(EN, GPIO.HIGH)  # Keep Master Enable ON (HIGH) the entire time!
    
    print("1. Clearing Row 1 to DARK...")
    send_128([0] * 128)
    time.sleep(2.0)

    print("2. First 8 bits (Bits 0..7)...")
    send_128([1]*8 + [0]*120)
    time.sleep(2.5)

    print("3. Next 8 bits (Bits 8..15)...")
    send_128([0]*8 + [1]*8 + [0]*112)
    time.sleep(2.5)
finally:
    GPIO.cleanup()
