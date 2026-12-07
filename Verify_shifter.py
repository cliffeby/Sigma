import time
from gpiozero import DigitalInputDevice, DigitalOutputDevice

# Start with ALL 4 pins floating (exact same state as after Ctrl+C exit!)
p17 = DigitalInputDevice(17)
p27 = DigitalInputDevice(27)
p22 = DigitalInputDevice(22)
p23 = DigitalInputDevice(23)

print("All 4 Shifter #1 pins floating (display should stay LIT right now)...")
time.sleep(3)

for gpio_num, dev in [(17, p17), (27, p27), (22, p22), (23, p23)]:
    dev.close()
    out = DigitalOutputDevice(gpio_num, initial_value=False)
    print(f"Driving GPIO {gpio_num} = LOW (0V)...")
    time.sleep(2)
    out.value = True
    print(f"Driving GPIO {gpio_num} = HIGH (3.3V)...")
    time.sleep(2)
    out.close()
    # Return to floating
    if gpio_num == 17: p17 = DigitalInputDevice(17)
    elif gpio_num == 27: p27 = DigitalInputDevice(27)
    elif gpio_num == 22: p22 = DigitalInputDevice(22)
    elif gpio_num == 23: p23 = DigitalInputDevice(23)

print("Test complete.")
