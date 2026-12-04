import RPi.GPIO as GPIO
import itertools
import time

PINS = [17, 27, 22, 23]  # Wired to J2 Pins 3, 5, 6, 9 via 74AHCT125
NAMES = {17: "J2-Pin3", 27: "J2-Pin5", 22: "J2-Pin6", 23: "J2-Pin9"}

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

try:
    for data_pin, clk_pin, lat_pin, en_pin in itertools.permutations(PINS):
        print(f"Testing -> DATA:{NAMES[data_pin]} CLK:{NAMES[clk_pin]} LAT:{NAMES[lat_pin]} EN:{NAMES[en_pin]}")
        
        # Disable output while shifting (TB62705CF ENABLE is active LOW)
        GPIO.output(en_pin, GPIO.HIGH)
        GPIO.output(lat_pin, GPIO.LOW)
        
        # Shift 128 bits of '1's across all chained TB62705CF chips
        GPIO.output(data_pin, GPIO.HIGH)
        for _ in range(128):
            GPIO.output(clk_pin, GPIO.HIGH)
            time.sleep(0.0001)
            GPIO.output(clk_pin, GPIO.LOW)
            time.sleep(0.0001)
            
        # Pulse LATCH high -> low, then pull ENABLE low to light LEDs
        GPIO.output(lat_pin, GPIO.HIGH)
        time.sleep(0.0005)
        GPIO.output(lat_pin, GPIO.LOW)
        GPIO.output(en_pin, GPIO.LOW)
        
        time.sleep(1.5)  # Pause 1.5s so you can see if LEDs light up!
finally:
    GPIO.cleanup()
