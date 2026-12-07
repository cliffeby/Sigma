import time
from gpiozero import DigitalOutputDevice

# ==========================================
# VERIFIED LEVEL SHIFTER #1 PINS ONLY
# ==========================================
oe  = DigitalOutputDevice(17, initial_value=True)   # J2 Pin 4 (Master Enable = ON)
stb = DigitalOutputDevice(27, initial_value=False)  # J2 Pin 3 (Latch)
sin = DigitalOutputDevice(22, initial_value=False)  # J2 Pin 5 (Serial Data)
clk = DigitalOutputDevice(23, initial_value=False)  # J2 Pin 7 (Serial Clock)

OFF    = 0
RED    = 1
GREEN  = 2
YELLOW = 3

# Middle slice (Row 3 of 0..6) of 5x7 characters so you can see distinct letter widths & colors on Row 5!
FONT_5X7 = {
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    '7': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    'W': [0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A],
    'I': [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    'N': [0x11, 0x11, 0x19, 0x15, 0x13, 0x11, 0x11],
    '!': [0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04],
    '$': [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    '0': [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
}

def render_single_row(text, colors, row_idx=3, reverse_modules=True, swap_rg=False):
    text = text.upper().ljust(8)[:8]
    if isinstance(colors, int):
        colors = [colors] * 8

    row_bits = []
    module_indices = range(7, -1, -1) if reverse_modules else range(8)

    for mod_i in module_indices:
        ch = text[mod_i]
        col = colors[mod_i]
        glyph_row = FONT_5X7.get(ch, FONT_5X7[' '])[row_idx]

        red_on   = 1 if (col & RED) else 0
        green_on = 1 if (col & GREEN) else 0

        r_bits = [(1 if (glyph_row & (1 << (4 - c))) else 0) & red_on for c in range(5)]
        g_bits = [(1 if (glyph_row & (1 << (4 - c))) else 0) & green_on for c in range(5)]

        if swap_rg:
            row_bits.extend(g_bits + r_bits)
        else:
            row_bits.extend(r_bits + g_bits)

    # Shift 80 bits into TB62705CF
    for bit in row_bits:
        sin.value = bool(bit)
        clk.on()
        clk.off()

    # Latch LOW -> HIGH
    stb.on()
    stb.off()

try:
    # 1. Recreate your exact verified stripe pattern (R, R, _, G, Y, Y, G, _) using solid blocks!
    print("1) Rendering your verified R, R, _, G, Y, Y, G, _ stripe test on Row 5...")
    # Using '0' row_idx=0 (0x0E = 3 middle dots) or 'W' row_idx=3 (0x15 = 3 dots)
    render_single_row("WWWWWWWW", [RED, RED, OFF, GREEN, YELLOW, YELLOW, GREEN, OFF], row_idx=3)
    time.sleep(4)

    # 2. Step through all 7 rows of "777 WIN!" slowly on Row 5 so you can watch the letter slices!
    print("2) Stepping through all 7 horizontal slices of '777 WIN!' (1s per slice)...")
    for r in range(7):
        print(f"   Showing font slice {r}/6")
        render_single_row("777 WIN!", [RED, RED, RED, OFF, GREEN, YELLOW, YELLOW, GREEN], row_idx=r)
        time.sleep(1.0)

    print("Holding final slice for 3 seconds...")
    time.sleep(3)

except KeyboardInterrupt:
    pass
finally:
    oe.off()
