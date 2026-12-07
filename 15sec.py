import RPi.GPIO as GPIO
import itertools
import time

# Exact physical wiring:
# GPIO 17 (HV1) -> J2 Pin 4
# GPIO 27 (HV2) -> J2 Pin 3
# GPIO 22 (HV3) -> J2 Pin 5
# GPIO 23 (HV4) -> J2 Pin 7
PINS = [17, 27, 22, 23]
NAMES = {17: "J2-Pin4", 27: "J2-Pin3", 22: "J2-Pin5", 23: "J2-Pin7"}

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def shift_pattern(data_pin, clk_pin, lat_pin, en_pin):
    GPIO.output(en_pin, GPIO.HIGH)
    GPIO.output(lat_pin, GPIO.LOW)
    for i in range(128):
        bit = 1 if ((i // 4) % 2 == 0) else 0
        GPIO.output(data_pin, GPIO.HIGH if bit else GPIO.LOW)
        GPIO.output(clk_pin, GPIO.HIGH)
        time.sleep(0.0002)
        GPIO.output(clk_pin, GPIO.LOW)
        time.sleep(0.0002)
    GPIO.output(lat_pin, GPIO.HIGH)

try:
    for idx, (d, c, l, e) in enumerate(itertools.permutations(PINS), 1):
        print(f"[{idx}/24] DATA:{NAMES[d]} | CLK:{NAMES[c]} | LAT:{NAMES[l]} | EN:{NAMES[e]}")
        shift_pattern(d, c, l, e)
        time.sleep(1.5)
finally:
    for p in PINS:
        GPIO.output(p, GPIO.HIGH)
