import RPi.GPIO as GPIO
import time

LAT = 17   # HV1 -> J2 Pin 4 (Top-2)    = LATCH (STB)
DATA = 27  # HV2 -> J2 Pin 3 (Bottom-2) = SERIAL DATA (SIN)
EN = 22    # HV3 -> J2 Pin 5 (Bottom-3) = ENABLE (OE - stays HIGH)
CLK = 23   # HV4 -> J2 Pin 9 (Bottom-5) = SERIAL CLOCK (CLK)

GPIO.setmode(GPIO.BCM)
for p in [LAT, DATA, EN, CLK]:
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
    GPIO.output(EN, GPIO.HIGH)
    for pos in range(128):
        frame = [0] * 128
        frame[pos] = 1
        send_128(frame)
        print(f"Bit {pos:03d} -> Watch single dot position & color (Red or Green)!")
        time.sleep(0.25)
finally:
    GPIO.cleanup()
