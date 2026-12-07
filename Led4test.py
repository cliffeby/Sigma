import RPi.GPIO as GPIO
import time

PINS = {
    "J2-Pin1 (GPIO 17)": 17,
    "J2-Pin3 (GPIO 27)": 27,
    "J2-Pin5 (GPIO 22)": 22,
    "J2-Pin9 (GPIO 23)": 23,
}

GPIO.setmode(GPIO.BCM)
for p in PINS.values():
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)  # Start all HIGH (Line 3 stays lit!)

try:
    input("Line 3 should be lit right now. Press Enter to test each pin LOW one by one...")
    for name, pin in PINS.items():
        GPIO.output(pin, GPIO.LOW)
        print(f"\n>>> {name} is now LOW (others HIGH).")
        obs = input("What happened? (e.g., 'went dark', 'moved to row 1', 'no change') -> ")
        GPIO.output(pin, GPIO.HIGH)
        time.sleep(0.2)
finally:
    GPIO.cleanup()
