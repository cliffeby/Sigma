import RPi.GPIO as GPIO
import time

# Confirmed [6/24-HIGH] Pinout:
DATA = 17  # HV1 -> J2-Pin4 (Top-2)
EN = 27    # HV2 -> J2-Pin3 (Bottom-2) - Held HIGH (LEDs ON)
CLK = 22   # HV3 -> J2-Pin5 (Bottom-3)
LAT = 23   # HV4 -> J2-Pin7 (Bottom-4)

GPIO.setmode(GPIO.BCM)
for p in [DATA, EN, CLK, LAT]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

def draw_static(bits):
    GPIO.output(EN, GPIO.HIGH)
    GPIO.output(LAT, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    # Pulse LATCH HIGH -> LOW to freeze bits cleanly in the registers
    GPIO.output(LAT, GPIO.HIGH)
    time.sleep(0.0002)
    GPIO.output(LAT, GPIO.LOW)

try:
    print("1. First 64 bits = 1, Last 64 bits = 0 (Shows which half is Red vs Green)...")
    draw_static([1]*64 + [0]*64)
    time.sleep(4.0)

    print("2. First 64 bits = 0, Last 64 bits = 1...")
    draw_static([0]*64 + [1]*64)
    time.sleep(4.0)

    print("3. Alternating 1, 0, 1, 0 across all 128 bits (Shows if Red/Green are interleaved)...")
    draw_static([i % 2 for i in range(128)])
    time.sleep(4.0)
finally:
    GPIO.output(EN, GPIO.HIGH)
    GPIO.output(LAT, GPIO.LOW)
