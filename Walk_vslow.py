import RPi.GPIO as GPIO
import time

LAT = 17   # HV1 -> J2 Pin 4 (Top-2)    = LATCH (STB)
DATA = 27  # HV2 -> J2 Pin 3 (Bottom-2) = SERIAL DATA (SIN)
EN = 22    # HV3 -> J2 Pin 5 (Bottom-3) = ENABLE (OE - stays HIGH)
CLK = 23   # HV4 -> J2 Pin 9 (Bottom-5) = SERIAL CLOCK (CLK)

GPIO.setmode(GPIO.BCM)
for p in [LAT, DATA, EN, CLK]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)

def send_128(bits):
    GPIO.output(LAT, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    # Pulse LATCH HIGH then back LOW to lock bits in TB62705CF
    GPIO.output(LAT, GPIO.HIGH)
    time.sleep(0.0002)
    GPIO.output(LAT, GPIO.LOW)

try:
    GPIO.output(EN, GPIO.HIGH)
    
    # 1. Flush all 128 bits to OFF (0) first so row goes completely dark!
    print("Clearing row to all OFF...")
    send_128([0] * 128)
    time.sleep(1.5)

    # 2. Walk a single dot across Bits 0..15 at 1 second per step
    for pos in range(16):
        frame = [0] * 128
        frame[pos] = 1
        send_128(frame)
        print(f"Bit {pos:02d} -> Look at which single LED (Red or Green) is lit!")
        time.sleep(1.0)
finally:
    GPIO.cleanup()
