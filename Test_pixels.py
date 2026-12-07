import RPi.GPIO as GPIO
import time

PIN1 = 17  # J2-Pin1
PIN3 = 27  # J2-Pin3
ROW_A1 = 22  # J2-Pin5 (Confirmed: HIGH = Line 3, LOW = Line 1!)
CLK = 23   # J2-Pin9 (Confirmed: Serial Clock!)

GPIO.setmode(GPIO.BCM)
for p in [PIN1, PIN3, ROW_A1, CLK]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def shift_pattern(data_pin, lat_pin):
    print(f"Testing DATA = {data_pin}, LATCH = {lat_pin} (Look for alternating ON/OFF LED dots!)")
    end_t = time.time() + 4.0
    row_bit = 0
    while time.time() < end_t:
        GPIO.output(lat_pin, GPIO.LOW)
        for i in range(128):
            # Shift alternating 1, 0, 1, 0 pattern so individual dots stand out!
            GPIO.output(data_pin, GPIO.HIGH if (i % 2 == 0) else GPIO.LOW)
            GPIO.output(CLK, GPIO.HIGH)
            time.sleep(0.0001)
            GPIO.output(CLK, GPIO.LOW)
            time.sleep(0.0001)
        GPIO.output(lat_pin, GPIO.HIGH)
        
        # Alternate between Line 1 and Line 3
        row_bit ^= 1
        GPIO.output(ROW_A1, row_bit)
        time.sleep(0.005)

try:
    shift_pattern(PIN1, PIN3)  # Case A: J2-Pin1 = DATA, J2-Pin3 = LATCH
    shift_pattern(PIN3, PIN1)  # Case B: J2-Pin3 = DATA, J2-Pin1 = LATCH
finally:
    GPIO.cleanup()
