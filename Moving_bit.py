import RPi.GPIO as GPIO
import time

LAT = 17   # HV1 -> J2 Pin 4 (Top-2)
EN = 27    # HV2 -> J2 Pin 3 (Bottom-2)
DATA = 22  # HV3 -> J2 Pin 5 (Bottom-3)
CLK = 23   # HV4 -> J2 Pin 9 (Bottom-5)

GPIO.setmode(GPIO.BCM)
for p in [LAT, EN, DATA, CLK]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def send_64(bits):
    GPIO.output(LAT, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        GPIO.output(CLK, GPIO.LOW)
    GPIO.output(LAT, GPIO.HIGH)

try:
    for pos in range(64):
        frame = [0] * 64
        frame[pos] = 1
        send_64(frame)
        print(f"Bit {pos:02d} -> Watch which character & color (Red or Green) lights up!")
        time.sleep(0.35)
finally:
    GPIO.cleanup()
