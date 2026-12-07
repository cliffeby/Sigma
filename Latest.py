import RPi.GPIO as GPIO
import time

EN = 17    # HV1 -> J2 Pin 4 (Top-2)    = ENABLE (HIGH = LEDs ON!)
CLK = 27   # HV2 -> J2 Pin 3 (Bottom-2) = CLOCK
LAT = 22   # HV3 -> J2 Pin 5 (Bottom-3) = LATCH (LOW while shifting, HIGH to display!)
DATA = 23  # HV4 -> J2 Pin 9 (Bottom-5) = SERIAL DATA

GPIO.setmode(GPIO.BCM)
for p in [EN, CLK, LAT, DATA]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def send_128(bits):
    GPIO.output(LAT, GPIO.LOW)   # Hold display steady while shifting
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(DATA, GPIO.LOW)  # Keep DATA low before opening latch
    GPIO.output(LAT, GPIO.HIGH)  # Open LATCH (HIGH) to show shifted bits!

try:
    GPIO.output(EN, GPIO.HIGH)   # Turn LEDs ON (HIGH)
    
    print("1. Clearing Row 1 to DARK...")
    send_128([0] * 128)
    time.sleep(2.0)

    print("2. Lighting ONLY first 8 bits (Bits 0..7)...")
    send_128([1]*8 + [0]*120)
    time.sleep(2.5)

    print("3. Lighting ONLY bits 8..15...")
    send_128([0]*8 + [1]*8 + [0]*112)
    time.sleep(2.5)
finally:
    send_128([0] * 128)
    GPIO.cleanup()
