import RPi.GPIO as GPIO
import time

# Exact physical wiring:
# 17 = J2-Pin4 | 27 = J2-Pin3 | 22 = J2-Pin5 | 23 = J2-Pin7 (+5V on J2-Pin8)
PINS = [17, 27, 22, 23]
NAMES = {17: "J2-Pin4", 27: "J2-Pin3", 22: "J2-Pin5", 23: "J2-Pin7"}

CANDIDATES = [
    ("[5/24]",  17, 22, 27, 23),  # DATA=J2-4, CLK=J2-5, LAT=J2-3, EN=J2-7
    ("[6/24]",  17, 22, 23, 27),  # DATA=J2-4, CLK=J2-5, LAT=J2-7, EN=J2-3
    ("[13/24]", 22, 17, 27, 23),  # DATA=J2-5, CLK=J2-4, LAT=J2-3, EN=J2-7
    ("[14/24]", 22, 17, 23, 27),  # DATA=J2-5, CLK=J2-4, LAT=J2-7, EN=J2-3
    ("[23/24]", 23, 22, 27, 17),  # DATA=J2-7, CLK=J2-5, LAT=J2-3, EN=J2-4
    ("[24/24]", 23, 22, 17, 27),  # DATA=J2-7, CLK=J2-5, LAT=J2-4, EN=J2-3
]

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def send_bits(d, c, l, e, bits):
    GPIO.output(e, GPIO.HIGH)
    GPIO.output(l, GPIO.LOW)
    for bit in bits:
        GPIO.output(d, GPIO.HIGH if bit else GPIO.LOW)
        GPIO.output(c, GPIO.HIGH)
        time.sleep(0.0002)
        GPIO.output(c, GPIO.LOW)
        time.sleep(0.0002)
    GPIO.output(l, GPIO.HIGH)

try:
    for label, d, c, l, e in CANDIDATES:
        print(f"\nTesting {label}: DATA={NAMES[d]} | CLK={NAMES[c]} | LAT={NAMES[l]} | EN={NAMES[e]}")
        # 1. Clear row dark first (1s) so you see a clean reset
        send_bits(d, c, l, e, [0] * 128)
        time.sleep(0.8)
        # 2. Draw crisp 4-ON / 4-OFF stripe pattern and hold
        stripes = [1 if ((i // 4) % 2 == 0) else 0 for i in range(128)]
        send_bits(d, c, l, e, stripes)
        input("Did Row 5 clear dark and then hold steady 4-ON/4-OFF stripes? Press Enter for next...")
finally:
    for p in PINS:
        GPIO.output(p, GPIO.HIGH)
