import RPi.GPIO as GPIO
import time

PINS = {
    "J2-Pin4 (GPIO 17)": 17,
    "J2-Pin3 (GPIO 27)": 27,
    "J2-Pin5 (GPIO 22)": 22,
    "J2-Pin9 (GPIO 23)": 23,
}

GPIO.setmode(GPIO.BCM)

try:
    input("Row 1 should be lit right now. Press Enter to test each pin individually...")
    for name, pin in PINS.items():
        GPIO.setup(pin, GPIO.OUT, initial=GPIO.HIGH)
        print(f"\n>>> {name} driven HIGH (5V).")
        h = input("Is Row 1 still lit? (y/n): ")
        
        GPIO.output(pin, GPIO.LOW)
        print(f">>> {name} driven LOW (0V).")
        l = input("Is Row 1 still lit? (y/n): ")
        
        # Return pin to INPUT (floating HIGH via level shifter) before testing next pin
        GPIO.setup(pin, GPIO.IN)
        time.sleep(0.2)
finally:
    GPIO.cleanup()
