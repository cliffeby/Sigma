import RPi.GPIO as GPIO
import time

# Exact physical wiring:
# 17 = J2-Pin4 | 27 = J2-Pin3 | 22 = J2-Pin5 (CONFIRMED CLOCK!) | 23 = J2-Pin7 (+5V on J2-Pin8)
PINS = [17, 27, 22, 23]
NAMES = {17: "J2-Pin4", 27: "J2-Pin3", 22: "J2-Pin5", 23: "J2-Pin7"}

# All 4 candidates that use CLK = 22 (J2-Pin5), now with EN = LOW (active-LOW Enable!)
CANDIDATES = [
    ("[5/24-LOW]",  17, 22, 27, 23),  # DATA=J2-4, CLK=J2-5, LAT=J2-3, EN=J2-7 (LOW)
    ("[6/24-LOW]",  17, 22, 23, 27),  # DATA=J2-4, CLK=J2-5, LAT=J2-7, EN=J2-3 (LOW)
    ("[23/24-LOW]", 23, 22, 27, 17),  # DATA=J2-7, CLK=J2-5, LAT=J2-3, EN=J2-4 (LOW)
    ("[24/24-LOW]", 23, 22, 17, 27),  # DATA=J2-7, CLK=J2-5, LAT=J2-4, EN=J2-3 (LOW)
]

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def send_bits(d, c, l, e, bits):
    GPIO.output(e, GPIO.HIGH)  # Blank outputs cleanly while shifting
    GPIO.output(l, GPIO.LOW)
    for bit in bits:
        GPIO.output(d, GPIO.HIGH if bit else GPIO.LOW)
        GPIO.output(c, GPIO.HIGH)
        time.sleep(0.0002)
        GPIO.output(c, GPIO.LOW)
        time.sleep(0.0002)
    GPIO.output(l, GPIO.HIGH)
    time.sleep(0.0002)
    GPIO.output(l, GPIO.LOW)
    GPIO.output(e, GPIO.LOW)   # Active-LOW Enable = Hold LEDs ON steadily!

try:
    for label, d, c, l, e in CANDIDATES:
        print(f"\nTesting {label}: DATA={NAMES[d]} | CLK={NAMES[c]} | LAT={NAMES[l]} | EN(LOW)={NAMES[e]}")
        send_bits(d, c, l, e, [0] * 128)
        time.sleep(0.8)
        stripes = [1 if ((i // 4) % 2 == 0) else 0 for i in range(128)]
        send_bits(d, c, l, e, stripes)
        input("Look at Row 5: Are steady 4-ON/4-OFF stripes lit right now? Press Enter for next...")
finally:
    GPIO.cleanup()
