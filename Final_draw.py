import RPi.GPIO as GPIO
import time

PIN17 = 17  # HV1 -> J2 Pin 4 (Top-2)    (DATA or CLK)
EN = 27     # HV2 -> J2 Pin 3 (Bottom-2) = MASTER ENABLE (Must stay HIGH!)
LAT = 22    # HV3 -> J2 Pin 5 (Bottom-3) = LATCH (Must stay HIGH to display!)
PIN23 = 23  # HV4 -> J2 Pin 9 (Bottom-5) (CLK or DATA)

GPIO.setmode(GPIO.BCM)
for p in [PIN17, EN, LAT, PIN23]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)

def test_stripe(data_pin, clk_pin, label):
    print(f"Testing {label}: Shifting 8 ON / 8 OFF stripes...")
    GPIO.output(LAT, GPIO.LOW)
    for i in range(128):
        bit = 1 if ((i // 8) % 2 == 0) else 0
        GPIO.output(data_pin, GPIO.HIGH if bit else GPIO.LOW)
        GPIO.output(clk_pin, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(clk_pin, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(LAT, GPIO.HIGH)  # Keep HIGH so LEDs stay lit!
    time.sleep(3.0)

try:
    test_stripe(PIN17, PIN23, "Case A: GPIO 17 (J2-4)=DATA, GPIO 23 (J2-9)=CLK")
    test_stripe(PIN23, PIN17, "Case B: GPIO 23 (J2-9)=DATA, GPIO 17 (J2-4)=CLK")
finally:
    GPIO.cleanup()
