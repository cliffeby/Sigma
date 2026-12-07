import RPi.GPIO as GPIO
import time

LAT = 17   # HV1 -> J2 Pin 4 (Top-2)    = LATCH (Transparent when HIGH, Latched when LOW)
DATA = 27  # HV2 -> J2 Pin 3 (Bottom-2) = SERIAL DATA (SIN)
EN = 22    # HV3 -> J2 Pin 5 (Bottom-3) = ENABLE (OE - stays HIGH)
CLK = 23   # HV4 -> J2 Pin 9 (Bottom-5) = SERIAL CLOCK (CLK)

GPIO.setmode(GPIO.BCM)
for p in [LAT, DATA, EN, CLK]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

def send_128(bits):
    GPIO.output(LAT, GPIO.LOW)  # Hold old data while shifting
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(DATA, GPIO.LOW) # Keep DATA low before opening latch!
    GPIO.output(LAT, GPIO.HIGH) # Open latch (HIGH) so shifted bits display!

try:
    GPIO.output(EN, GPIO.HIGH)
    
    print("1. Clearing all 128 bits to 0 (Row should go DARK)...")
    send_128([0] * 128)
    time.sleep(2.0)

    print("2. Lighting ONLY first 8 bits (Bits 0..7)...")
    send_128([1]*8 + [0]*120)
    time.sleep(2.0)

    print("3. Lighting ONLY bits 8..15...")
    send_128([0]*8 + [1]*8 + [0]*112)
    time.sleep(2.0)
finally:
    send_128([0] * 128)
    GPIO.cleanup()
