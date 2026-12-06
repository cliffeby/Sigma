import RPi.GPIO as GPIO
import itertools
import time

PINS = [17, 27, 22, 23]  # Wired to J2 Pins 3, 5, 6, 9 via 4-ch level shifter
NAMES = {17: "J2-Pin3", 27: "J2-Pin5", 22: "J2-Pin6", 23: "J2-Pin9"}

GPIO.setmode(GPIO.BCM)
for p in PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

try:
    for data_pin, clk_pin, lat_pin, aux_pin in itertools.permutations(PINS):
        print(f"Testing -> DATA:{NAMES[data_pin]} CLK:{NAMES[clk_pin]} LAT:{NAMES[lat_pin]} AUX/ROW:{NAMES[aux_pin]}")
        
        end_time = time.time() + 3.0  # Test each combination for 3 full seconds
        row_state = 0
        
        while time.time() < end_time:
            # Shift 128 '1's into the column registers
            GPIO.output(lat_pin, GPIO.LOW)
            GPIO.output(data_pin, GPIO.HIGH)
            for _ in range(128):
                GPIO.output(clk_pin, GPIO.HIGH)
                GPIO.output(clk_pin, GPIO.LOW)
            
            # Pulse LATCH high -> low
            GPIO.output(lat_pin, GPIO.HIGH)
            GPIO.output(lat_pin, GPIO.LOW)
            
            # Toggle the 4th pin (in case it clocks the 74HC74 row counter or pulses ENABLE)
            row_state ^= 1
            GPIO.output(aux_pin, row_state)
            time.sleep(0.002)

except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()
