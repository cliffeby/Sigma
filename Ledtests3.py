import RPi.GPIO as GPIO
import itertools
import time

PINS = [17, 27, 22, 23]  # Wired to J2 Pins 1, 3, 5, 9 (with J2 Pin 8 tied to +5V)
NAMES = {17: "J2-Pin1", 27: "J2-Pin3", 22: "J2-Pin5", 23: "J2-Pin9"}

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

try:
    for data_pin, clk_pin, lat_pin, row_clk_pin in itertools.permutations(PINS):
        print(f"Testing -> DATA:{NAMES[data_pin]} CLK:{NAMES[clk_pin]} LAT(idle-H):{NAMES[lat_pin]} ROW_CLK:{NAMES[row_clk_pin]}")
        
        end_time = time.time() + 2.5
        while time.time() < end_time:
            # Shift 128 '1's into the TB62705CF chain
            GPIO.output(data_pin, GPIO.HIGH)
            for _ in range(128):
                GPIO.output(clk_pin, GPIO.HIGH)
                time.sleep(0.0002)
                GPIO.output(clk_pin, GPIO.LOW)
                time.sleep(0.0002)
            
            # Active-low LATCH pulse (matches +5V idle on J2 Pin 5)
            GPIO.output(lat_pin, GPIO.LOW)
            time.sleep(0.0003)
            GPIO.output(lat_pin, GPIO.HIGH)
            
            # Advance the U1 (74HC74) row-scan flip-flop
            GPIO.output(row_clk_pin, GPIO.HIGH)
            time.sleep(0.0003)
            GPIO.output(row_clk_pin, GPIO.LOW)
            time.sleep(0.002)

except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()
