import RPi.GPIO as GPIO
import time

# Exact physical wiring:
# 17 = J2-Pin4 | 27 = J2-Pin3 | 22 = J2-Pin5 (CLK) | 23 = J2-Pin7 (+5V on J2-Pin8)
PINS = [17, 27, 22, 23]
NAMES = {17: "J2-Pin4", 27: "J2-Pin3", 22: "J2-Pin5", 23: "J2-Pin7"}

CANDIDATES = [
    ("[5/24-HIGH]",  17, 22, 27, 23),  # DATA=J2-4, CLK=J2-5, LAT=J2-3, EN=J2-7 (HIGH)
    ("[6/24-HIGH]",  17, 22, 23, 27),  # DATA=J2-4, CLK=J2-5, LAT=J2-7, EN=J2-3 (HIGH)
    ("[23/24-HIGH]", 23, 22, 27, 17),  # DATA=J2-7, CLK=J2-5, LAT=J2-3, EN=J2-4 (HIGH)
    ("[24/24-HIGH]", 23, 22, 17, 27),  # DATA=J2-7, CLK=J2-5, LAT=J2-4, EN=J2-3 (HIGH)
]

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

STRIPES = [1 if ((i // 4) % 2 == 0) else 0 for i in range(128)]

def send_frame(d, c, l, e, bits):
    GPIO.output(e, GPIO.HIGH)  # Active-HIGH Enable = LEDs ON!
    GPIO.output(l, GPIO.LOW)
    for bit in bits:
        GPIO.output(d, GPIO.HIGH if bit else GPIO.LOW)
        GPIO.output(c, GPIO.HIGH)
        time.sleep(0.0001)     # Let 10k level-shifter pull-up reach 5.0V
        GPIO.output(c, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(l, GPIO.HIGH)
    time.sleep(0.0001)
    GPIO.output(l, GPIO.LOW)

try:
    for label, d, c, l, e in CANDIDATES:
        print(f"Refreshing {label} for 4 seconds: DATA={NAMES[d]} | CLK={NAMES[c]} | LAT={NAMES[l]} | EN={NAMES[e]}")
        end_t = time.time() + 4.0
        while time.time() < end_t:
            send_frame(d, c, l, e, STRIPES)
            time.sleep(0.005)
finally:
    for p in PINS:
        GPIO.output(p, GPIO.HIGH)
