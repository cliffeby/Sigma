import RPi.GPIO as GPIO
import time

# Confirmed: GPIO 23 (J2-7) = CLOCK, GPIO 22 (J2-5) = DATA
CLK = 23   # HV4 -> J2-Pin7 (Bottom-4)
DATA = 22  # HV3 -> J2-Pin5 (Bottom-3)
PIN17 = 17 # HV1 -> J2-Pin4 (Top-2)
PIN27 = 27 # HV2 -> J2-Pin3 (Bottom-2)

GPIO.setmode(GPIO.BCM)
for p in [CLK, DATA, PIN17, PIN27]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def draw_stripes(lat_pin, en_pin, label):
    print(f"Testing {label}...")
    GPIO.output(en_pin, GPIO.HIGH)
    GPIO.output(lat_pin, GPIO.LOW)
    for i in range(128):
        bit = 1 if ((i // 4) % 2 == 0) else 0
        GPIO.output(DATA, GPIO.HIGH if bit else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(lat_pin, GPIO.HIGH)
    time.sleep(3.5)

try:
    draw_stripes(PIN17, PIN27, "Case A: LAT=GPIO 17 (J2-4), EN=GPIO 27 (J2-3)")
    draw_stripes(PIN27, PIN17, "Case B: LAT=GPIO 27 (J2-3), EN=GPIO 17 (J2-4)")
finally:
    for p in [CLK, DATA, PIN17, PIN27]:
        GPIO.output(p, GPIO.HIGH)
