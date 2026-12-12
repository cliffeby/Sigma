import RPi.GPIO as GPIO
import time
import sys

# Baseline from Rg_final.py Case B (verified): CLK=23, DATA=22, STB=27 (low->high latches), OE=17 (HIGH = on)
CLK, DATA, STB, OE = 23, 22, 27, 17
# Row address pins. A0/A1 are the first two row lines; 13 and 19 are the extra candidate lines.
A0, A1 = 5, 6
# J2 pins 1, 3, 5, 6 (user numbering: bottom row 1-5, top row 6-10) via TXS0108E A1..A4 -> B1..B4
ROW_GPIOS = [5, 6, 13, 19]
ROW_J2_PINS = [1, 3, 5, 6]
ROW_PINS = ROW_GPIOS

GPIO.setmode(GPIO.BCM)
for p in [CLK, DATA, STB]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)
GPIO.setup(OE, GPIO.OUT, initial=GPIO.LOW)
for p in ROW_PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)


def set_row(r):
    # r in 0..7. J2-1 (GPIO5)=bit0, J2-6 (GPIO19)=bit1, J2-3 (GPIO6)=bit2, J2-5 (GPIO13)=enable
    GPIO.output(13, GPIO.HIGH)
    GPIO.output(5, GPIO.HIGH if r & 1 else GPIO.LOW)
    GPIO.output(19, GPIO.HIGH if r & 2 else GPIO.LOW)
    GPIO.output(6, GPIO.HIGH if r & 4 else GPIO.LOW)


def send(bits):
    GPIO.output(STB, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(STB, GPIO.HIGH)
    GPIO.output(OE, GPIO.HIGH)


def single_bit(pos, length):
    return [1 if i == pos else 0 for i in range(length)]


def send_clean(bits):
    # Flush the whole chain with zeros first so stale data cannot show up.
    send([0] * 160 + list(bits))


# Simple 5x3 font - each character is 5 columns wide, 3 rows tall
# Format: character -> 3 rows of 5-bit patterns (each row is a 5-bit column index)
# Using Bit 1 (RED) for character pixels
FONT_5x3 = {
    ' ': [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]],  # Space
    'H': [[1, 0, 0, 0, 1], [1, 0, 0, 0, 1], [1, 1, 1, 1, 1]],  # H
    'I': [[1, 1, 1, 1, 1], [0, 0, 1, 0, 0], [1, 1, 1, 1, 1]],  # I
    'L': [[1, 0, 0, 0, 0], [1, 0, 0, 0, 0], [1, 1, 1, 1, 1]],  # L
    'O': [[0, 1, 1, 1, 0], [1, 0, 0, 0, 1], [0, 1, 1, 1, 0]],  # O
    'P': [[1, 1, 1, 1, 0], [1, 0, 0, 0, 1], [1, 1, 1, 1, 0]],  # P (without descender)
    'E': [[1, 1, 1, 1, 1], [1, 0, 0, 0, 0], [1, 1, 1, 1, 1]],  # E
    'U': [[1, 0, 0, 0, 1], [1, 0, 0, 0, 1], [0, 1, 1, 1, 0]],  # U
    'Y': [[1, 0, 0, 0, 1], [0, 1, 0, 1, 0], [0, 0, 1, 0, 0]],  # Y
    'W': [[1, 0, 0, 0, 1], [1, 0, 1, 0, 1], [0, 1, 0, 1, 0]],  # W
    'A': [[0, 1, 1, 1, 0], [1, 0, 0, 0, 1], [1, 0, 0, 0, 1]],  # A
    'B': [[1, 1, 1, 1, 0], [1, 0, 0, 0, 1], [1, 1, 1, 1, 0]],  # B
    'C': [[0, 1, 1, 1, 1], [1, 0, 0, 0, 0], [0, 1, 1, 1, 1]],  # C
    'D': [[1, 1, 1, 1, 0], [1, 0, 0, 0, 1], [1, 1, 1, 1, 0]],  # D
    'F': [[1, 1, 1, 1, 1], [1, 0, 0, 0, 0], [1, 0, 0, 0, 0]],  # F
    'G': [[0, 1, 1, 1, 1], [1, 0, 0, 1, 0], [0, 1, 1, 1, 1]],  # G
    'J': [[0, 0, 0, 0, 1], [1, 0, 0, 0, 1], [0, 1, 1, 1, 0]],  # J
    'K': [[1, 0, 0, 1, 0], [1, 0, 1, 0, 0], [1, 0, 0, 1, 0]],  # K
    'M': [[1, 1, 0, 1, 1], [1, 0, 1, 0, 1], [1, 0, 0, 0, 1]],  # M
    'N': [[1, 0, 0, 0, 1], [1, 1, 0, 0, 1], [1, 0, 1, 1, 1]],  # N
    'Q': [[0, 1, 1, 1, 0], [1, 0, 0, 1, 1], [0, 1, 1, 0, 1]],  # Q
    'R': [[1, 1, 1, 1, 0], [1, 0, 0, 1, 0], [1, 0, 0, 0, 1]],  # R
    'S': [[0, 1, 1, 1, 1], [0, 1, 1, 0, 0], [1, 1, 1, 1, 0]],  # S
    'T': [[1, 1, 1, 1, 1], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0]],  # T
    'V': [[1, 0, 0, 0, 1], [1, 0, 0, 0, 1], [0, 1, 0, 1, 0]],  # V
    'X': [[1, 0, 0, 0, 1], [0, 1, 0, 1, 0], [1, 0, 0, 0, 1]],  # X
    'Z': [[1, 1, 1, 1, 1], [0, 0, 1, 0, 0], [1, 1, 1, 1, 1]],  # Z
}


def text_to_bitpattern(text, bit_to_use=1):
    """Convert text to a scrolling bit pattern.
    
    Args:
        text: String to display (use uppercase letters)
        bit_to_use: Which bit (0-3) to use for character pixels (default=1 for RED)
    
    Returns:
        List of individual bits (0 or 1) for the shift register, 64+ bits total
    """
    # Build pattern: each character is 5 columns + 1 blank spacer, all expanded to 4-bit values
    pattern = []
    
    for char in text.upper():
        if char not in FONT_5x3:
            char = ' '  # Fallback to space
        
        char_rows = FONT_5x3[char]
        
        # For each of the 3 rows in the character
        for row in char_rows:
            # Convert each pixel in the row to a 4-bit color value
            for pixel in row:
                # Create 4-bit pattern where only bit_to_use is set if pixel is on
                for bit_idx in range(4):
                    if pixel and bit_idx == bit_to_use:
                        pattern.append(1)  # This bit is set
                    else:
                        pattern.append(0)  # This bit is clear
        
        # Add spacer column between characters (1 column × 3 rows of 4-bit values)
        for _ in range(3):  # 3 rows
            for bit_idx in range(4):
                pattern.append(0)  # All bits 0 (blank spacer)
    
    # Pad to 64 bits minimum
    while len(pattern) < 64:
        pattern.append(0)
    
    return pattern[:64]  # Truncate to 64 bits


def scroll_text(text, scroll_speed=0.08, bit_to_use=1):
    """Display scrolling text across rows 0-6.
    
    Args:
        text: Text to scroll (will be converted to uppercase)
        scroll_speed: Delay per scroll frame in seconds
        bit_to_use: Which bit (0-3) to use for character pixels
    """
    test_rows = list(range(7))  # Rows 0-6
    
    # Convert text to bit pattern (each pixel expanded to 4 bits)
    base_pattern = text_to_bitpattern(text, bit_to_use)
    
    # Create extended pattern for scrolling (wrap around)
    extended_pattern = base_pattern + [0] * 64  # Add blank space at end
    
    print(f"\n{'='*70}")
    print(f"SCROLLING TEXT: '{text.upper()}'")
    print(f"{'='*70}")
    print(f"Scrolling text across rows 0-6 using Bit {bit_to_use}...")
    print(f"Pattern length: {len(base_pattern)} bits")
    print(f"{'='*70}\n")
    
    # Scroll until text exits screen
    for scroll_pos in range(len(extended_pattern)):
        # Get 64-bit window at this scroll position
        window_start = scroll_pos
        window_end = scroll_pos + 64
        
        # Handle wrapping
        if window_end <= len(extended_pattern):
            rotated = extended_pattern[window_start:window_end]
        else:
            # Wrap around
            rotated = extended_pattern[window_start:] + extended_pattern[:window_end - len(extended_pattern)]
        
        # Send pattern to shift registers ONCE at this scroll position
        # Pattern is already expanded to individual bits
        GPIO.output(STB, GPIO.LOW)
        for bit in rotated:
            GPIO.output(DATA, GPIO.HIGH if bit else GPIO.LOW)
            GPIO.output(CLK, GPIO.HIGH)
            time.sleep(0.0001)
            GPIO.output(CLK, GPIO.LOW)
            time.sleep(0.0001)
        GPIO.output(STB, GPIO.HIGH)
        
        # Multiplex rows while OE is on
        GPIO.output(OE, GPIO.HIGH)
        frame_start = time.time()
        
        while time.time() - frame_start < scroll_speed:
            for row in test_rows:
                set_row(row)
                time.sleep(0.003)  # 3ms per row display
        
        GPIO.output(OE, GPIO.LOW)
    
    print("Text scroll complete!")
    GPIO.output(OE, GPIO.LOW)


def fill():
    # Clean chain, then L ones: stages 0..L-1 are 1. Each extra 1 should light one new pixel.
    row = int(input("Row select 0-7 [0]: ") or 0)
    set_row(row)
    maxl = int(input("Max L [40]: ") or 40)
    for n in range(1, maxl + 1):
        send_clean([1] * n)
        input(f"L={n}: stages 0..{n - 1} are 1. Which pixels are lit in total? Enter...")


def bitwalk():
    # Light one bit at a time; note which matrix/column/color lights for each index.
    length = int(input("Frame length to shift [24]: ") or 24)
    row = int(input("Row select 0-7 [0]: ") or 0)
    delay = float(input("Seconds per bit [1.5]: ") or 1.5)
    set_row(row)
    for pos in range(length):
        send_clean(single_bit(pos, length))
        print(f"bit {pos}: sent as 1 in a {length}-bit frame (index counted from FIRST clocked bit)")
        time.sleep(delay)


def chain():
    # Shift one 1 then N zeros. The 1 reaches the last stage after (chain_length - 1) extra clocks;
    # the N where the LED first lights is the chain length.
    row = int(input("Row select 0-7 [0]: ") or 0)
    set_row(row)
    maxn = int(input("Max N [40]: ") or 40)
    print("Each step: one 1 followed by N zeros (N=0 means the 1 sits in stage 0, the stage nearest DATA).")
    for n in range(0, maxn + 1):
        send_clean([1] + [0] * n)
        print(f"N={n}: the 1 is in stage {n} (total {n + 1} clocks)")
        input("Describe what lit (matrix, column, color) then Enter...")


def rowscan():
    # Same all-on pattern on each row selection; shows which A0/A1 values move the lit row.
    length = int(input("Frame length [128]: ") or 128)
    for r in range(8):
        set_row(r)
        send([1] * length)
        print(f"row {r + 1} (A2,A1,A0 = {r >> 2 & 1},{r >> 1 & 1},{r & 1})")
        input("Note which row lit, Enter for next...")


def pulse():
    # Test whether A0 or A1 is a row clock: hold the other pin fixed, pulse this one, watch the lit row.
    name = input("Pulse which pin, A0 or A1 [A0]: ").strip().upper() or "A0"
    pin, other = (A0, A1) if name == "A0" else (A1, A0)
    other_level = int(input(f"Hold the other pin at 0 or 1 [1]: ") or 1)
    idle = int(input("Idle level of the pulsed pin 0 or 1 [1]: ") or 1)
    length = int(input("Frame length [128]: ") or 128)
    send([1] * length)
    GPIO.output(other, GPIO.HIGH if other_level else GPIO.LOW)
    GPIO.output(pin, GPIO.HIGH if idle else GPIO.LOW)
    time.sleep(0.5)
    for n in range(1, 17):
        GPIO.output(pin, GPIO.LOW if idle else GPIO.HIGH)
        time.sleep(0.05)
        GPIO.output(pin, GPIO.HIGH if idle else GPIO.LOW)
        print(f"pulse {n} done; row now lit?")
        input("Note which row(s) lit (or none), Enter for next pulse (Ctrl+C to stop)...")


def meter_check():
    # Hold each A0/A1 combination steady without clocking new LED data.
    GPIO.output(OE, GPIO.LOW)
    for a1, a0 in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        GPIO.output(A0, GPIO.HIGH if a0 else GPIO.LOW)
        GPIO.output(A1, GPIO.HIGH if a1 else GPIO.LOW)
        print(f"Hold A1,A0 = {a1},{a0}; measure the selected panel pin to panel GND.")
        input("Record the DC voltage, then press Enter for the next combination...")


def scan16():
    # Try all 16 levels of the four candidate row lines with one all-on frame latched.
    length = int(input("Frame length [128]: ") or 128)
    send([1] * length)
    for n in range(16):
        levels = [(n >> i) & 1 for i in range(4)]
        for gpio, level in zip(ROW_GPIOS, levels):
            GPIO.output(gpio, GPIO.HIGH if level else GPIO.LOW)
        state = "  ".join(f"J2-{p}={l}" for p, l in zip(ROW_J2_PINS, levels))
        print(f"combo {n:2d}: {state}")
        input("Which row(s) lit, or none? Enter for next...")


def levelprobe():
    # Separate the DATA pin level at latch time from the clocked-in contents.
    row = int(input("Row select 0-7 [0]: ") or 0)
    set_row(row)

    def latch(data_level):
        GPIO.output(DATA, GPIO.HIGH if data_level else GPIO.LOW)
        GPIO.output(STB, GPIO.LOW)
        time.sleep(0.001)
        GPIO.output(STB, GPIO.HIGH)
        GPIO.output(OE, GPIO.HIGH)

    def clocks(n, data_level):
        GPIO.output(STB, GPIO.LOW)
        GPIO.output(DATA, GPIO.HIGH if data_level else GPIO.LOW)
        for _ in range(n):
            GPIO.output(CLK, GPIO.HIGH)
            time.sleep(0.0001)
            GPIO.output(CLK, GPIO.LOW)
            time.sleep(0.0001)

    steps = [
        ("A: 160 clocks with DATA=0, latch with DATA=0 (expect blank)", lambda: (clocks(160, 0), latch(0))),
        ("B: same chain contents, but DATA pin held HIGH at latch, no clocks", lambda: latch(1)),
        ("C: 160 clocks with DATA=1, latch with DATA=1 (expect all lit)", lambda: (clocks(160, 1), latch(1))),
        ("D: same chain contents (all ones), but DATA pin LOW at latch", lambda: latch(0)),
        ("E: no clocks at all, DATA=1, latch", lambda: (clocks(0, 1), latch(1))),
        ("F: 1 clock with DATA=1 after clean zero flush, then DATA LOW at latch", lambda: (clocks(160, 0), clocks(1, 1), latch(0))),
    ]
    for label, action in steps:
        action()
        input(f"{label}\n   What is lit? Enter for next...")


def roles():
    # Reassign which of GPIO 23/22/27/17 plays CLK/DATA/STB/OE; no rewiring needed.
    global CLK, DATA, STB, OE
    print(f"Current: CLK={CLK} DATA={DATA} STB={STB} OE={OE}")
    clk = int(input(f"CLK GPIO [{CLK}]: ") or CLK)
    data = int(input(f"DATA GPIO [{DATA}]: ") or DATA)
    stb = int(input(f"STB GPIO [{STB}]: ") or STB)
    oe = int(input(f"OE GPIO [{OE}]: ") or OE)
    if len({clk, data, stb, oe}) != 4:
        print("Each role needs a different GPIO; unchanged.")
        return
    CLK, DATA, STB, OE = clk, data, stb, oe
    for p in (CLK, DATA, STB):
        GPIO.output(p, GPIO.HIGH)
    GPIO.output(OE, GPIO.LOW)
    print(f"Now: CLK={CLK} DATA={DATA} STB={STB} OE={OE}")


def permscan():
    # Try every CLK/DATA/STB/OE assignment over GPIO 23/22/27/17 with the row address/enable driven.
    global CLK, DATA, STB, OE
    import itertools
    row = int(input("Row select 0-7 [7]: ") or 7)
    hold = float(input("Seconds per L [2]: ") or 2)
    saved = (CLK, DATA, STB, OE)
    results = []
    for clk, data, stb, oe in itertools.permutations([23, 22, 27, 17]):
        CLK, DATA, STB, OE = clk, data, stb, oe
        for p in (CLK, DATA, STB):
            GPIO.output(p, GPIO.HIGH)
        GPIO.output(OE, GPIO.LOW)
        set_row(row)
        print(f"\nCLK=GPIO{clk} DATA=GPIO{data} STB=GPIO{stb} OE=GPIO{oe}")
        counts = []
        for n in (1, 2):
            send_clean([1] * n)
            time.sleep(hold)
            counts.append(input(f"  L={n}: approx pixels lit (number, or 'flash'/'all'/'none'): ").strip())
        results.append((clk, data, stb, oe, counts))
    print("\nCLK DATA STB OE   L=1   L=2")
    for clk, data, stb, oe, counts in results:
        print(f"{clk:>3} {data:>4} {stb:>3} {oe:>2}   {counts[0]:>5} {counts[1]:>5}")
    CLK, DATA, STB, OE = saved


def pinprobe():
    # Hold each control GPIO LOW then HIGH on its own, with the others HIGH, and note what the panel does.
    row = int(input("Row select 0-7 [7]: ") or 7)
    set_row(row)
    for p in (CLK, DATA, STB, OE):
        GPIO.output(p, GPIO.HIGH)
    send_clean([1])
    for p, name in ((CLK, "J2-4"), (DATA, "J2-10"), (STB, "J2-8"), (OE, "J2-9")):
        GPIO.output(p, GPIO.LOW)
        input(f"GPIO{p} ({name}) held LOW. What changed (blank / row moved / pixels / nothing)? Enter...")
        GPIO.output(p, GPIO.HIGH)
        input(f"GPIO{p} ({name}) back HIGH. What is lit now? Enter...")


def pinstate():
    # Fixed static states for meter work: baseline (all HIGH) between every step so readings are comparable.
    row = int(input("Row select 0-7 [7]: ") or 7)
    set_row(row)
    pins = ((CLK, "J2-4"), (DATA, "J2-10"), (STB, "J2-8"), (OE, "J2-9"))
    for p, _ in pins:
        GPIO.output(p, GPIO.HIGH)
    input("State 0: all four control pins HIGH. Read U7 pins 2, 3, 4, 13. Enter...")
    for p, name in pins:
        GPIO.output(p, GPIO.LOW)
        input(f"State: only {name} (GPIO{p}) LOW, others HIGH. Read U7 pins 2, 3, 4, 13. Enter...")
        GPIO.output(p, GPIO.HIGH)
        input(f"Baseline again (all HIGH). Read U7 pins 2, 3, 4, 13; should match State 0. Enter...")


def sendinv(bits, clk_inv, data_inv):
    # Same as send() but CLK/DATA can be inverted (idle/active levels swapped) for the NOR-gated J2 inputs.
    hi, lo = GPIO.HIGH, GPIO.LOW
    clk_idle, clk_act = (hi, lo) if clk_inv else (lo, hi)
    GPIO.output(CLK, clk_idle)
    GPIO.output(STB, GPIO.LOW)
    for b in bits:
        bit = (not b) if data_inv else b
        GPIO.output(DATA, hi if bit else lo)
        GPIO.output(CLK, clk_act)
        time.sleep(0.0001)
        GPIO.output(CLK, clk_idle)
        time.sleep(0.0001)
    GPIO.output(STB, GPIO.HIGH)


def invtest():
    # Roles from the U7 voltage table: J2-8 = CLK (inverted), J2-4 = DATA, J2-9 = LATCH, J2-10 = output enable (HIGH = on).
    global CLK, DATA, STB, OE
    saved = (CLK, DATA, STB, OE)
    CLK, DATA, STB, OE = 27, 23, 17, 22
    for p in (CLK, DATA, STB, OE):
        GPIO.output(p, GPIO.HIGH)
    row = int(input("Row select 0-7 [7]: ") or 7)
    set_row(row)
    maxl = int(input("Max L [6]: ") or 6)
    for data_inv in (True, False):
        print(f"\n--- CLK inverted, DATA {'inverted' if data_inv else 'NOT inverted'} ---")
        for n in range(1, maxl + 1):
            sendinv([0] * 160 + [1] * n, True, data_inv)
            GPIO.output(OE, GPIO.HIGH)
            input(f"L={n}: how many pixels lit (expect {n} if correct)? Enter...")
    CLK, DATA, STB, OE = saved


def sinprobe():
    # Systematically map which row pins gate U7 pin 2 (SIN).
    # Test: (1) all rows HIGH, (2) each row pin individually LOW, (3) all LOW.
    # Measure SIN (U7 pin 2) with DATA HIGH and LOW at each step, then summarize results.
    global CLK, DATA, STB, OE
    saved = (CLK, DATA, STB, OE)
    CLK, DATA, STB, OE = 27, 23, 17, 22
    for p in (CLK, STB, OE):
        GPIO.output(p, GPIO.HIGH)
    rows = [5, 6, 13, 19]
    j2_pins = [1, 3, 5, 6]
    row_names = ["J2-1 (GPIO5)", "J2-3 (GPIO6)", "J2-5 (GPIO13)", "J2-6 (GPIO19)"]

    results = []

    # Test 1: Baseline - all row pins HIGH
    for g in rows:
        GPIO.output(g, GPIO.HIGH)
    for d in (1, 0):
        GPIO.output(DATA, GPIO.HIGH if d else GPIO.LOW)
        result = input(f"Baseline: all row pins HIGH; J2-4 (DATA) = {'HIGH' if d else 'LOW'}. U7 pin 2 voltage? Enter: ").strip()
        results.append(("all HIGH", "DATA" + ("_H" if d else "_L"), result))

    # Test 2: Each row pin individually LOW, others HIGH
    for i, (gpio, name) in enumerate(zip(rows, row_names)):
        for g in rows:
            GPIO.output(g, GPIO.HIGH)
        GPIO.output(gpio, GPIO.LOW)
        for d in (1, 0):
            GPIO.output(DATA, GPIO.HIGH if d else GPIO.LOW)
            result = input(f"Only {name} LOW, others HIGH; J2-4 (DATA) = {'HIGH' if d else 'LOW'}. U7 pin 2 voltage? Enter: ").strip()
            results.append((f"only {name} LOW", "DATA" + ("_H" if d else "_L"), result))

    # Test 3: All row pins LOW
    for g in rows:
        GPIO.output(g, GPIO.LOW)
    for d in (1, 0):
        GPIO.output(DATA, GPIO.HIGH if d else GPIO.LOW)
        result = input(f"All row pins LOW; J2-4 (DATA) = {'HIGH' if d else 'LOW'}. U7 pin 2 voltage? Enter: ").strip()
        results.append(("all LOW", "DATA" + ("_H" if d else "_L"), result))

    # Print summary
    print("\n" + "="*70)
    print("SIN (U7 pin 2) MAPPING SUMMARY")
    print("="*70)
    print(f"{'Row Config':<30} {'DATA Level':<12} {'U7 pin 2 voltage':<20}")
    print("-"*70)
    for config, data_level, voltage in results:
        print(f"{config:<30} {data_level:<12} {voltage:<20}")
    print("="*70)
    print("Analysis: Does SIN respond to individual row pins? Which ones affect it?")
    print("          Does DATA level affect SIN independently?")

    CLK, DATA, STB, OE = saved


def sincheck():
    # Diagnostic: Does SIN (U7 pin 2) respond when CLK, STB, or OE are held LOW?
    # Since row pins don't affect SIN, test whether the control signals do.
    global CLK, DATA, STB, OE
    saved = (CLK, DATA, STB, OE)
    CLK, DATA, STB, OE = 27, 23, 17, 22
    for p in (CLK, STB, OE):
        GPIO.output(p, GPIO.HIGH)
    GPIO.output(DATA, GPIO.HIGH)

    print("\n" + "="*70)
    print("SIN (U7 pin 2) DIAGNOSTIC: Testing Control Signal Effects")
    print("="*70)
    print("Row pins had NO effect (all zero). Testing CLK, STB, OE, DATA.\n")

    results = []

    # Baseline: all HIGH
    for p in (CLK, STB, OE):
        GPIO.output(p, GPIO.HIGH)
    result = input("Baseline: CLK, STB, OE, DATA all HIGH. U7 pin 2 voltage? Enter: ").strip()
    results.append(("CLK=H STB=H OE=H DATA=H", result))

    # Pull CLK LOW
    GPIO.output(CLK, GPIO.LOW)
    result = input("CLK pulled LOW, others HIGH. U7 pin 2 voltage? Enter: ").strip()
    results.append(("CLK=L STB=H OE=H DATA=H", result))
    GPIO.output(CLK, GPIO.HIGH)

    # Pull STB LOW
    GPIO.output(STB, GPIO.LOW)
    result = input("STB pulled LOW, others HIGH. U7 pin 2 voltage? Enter: ").strip()
    results.append(("CLK=H STB=L OE=H DATA=H", result))
    GPIO.output(STB, GPIO.HIGH)

    # Pull OE LOW
    GPIO.output(OE, GPIO.LOW)
    result = input("OE pulled LOW, others HIGH. U7 pin 2 voltage? Enter: ").strip()
    results.append(("CLK=H STB=H OE=L DATA=H", result))
    GPIO.output(OE, GPIO.HIGH)

    # Pull DATA LOW
    GPIO.output(DATA, GPIO.LOW)
    result = input("DATA pulled LOW, others HIGH. U7 pin 2 voltage? Enter: ").strip()
    results.append(("CLK=H STB=H OE=H DATA=L", result))
    GPIO.output(DATA, GPIO.HIGH)

    # Print summary
    print("\n" + "="*70)
    print("RESULTS")
    print("-"*70)
    print(f"{'Control Signal State':<30} {'U7 pin 2 voltage':<20}")
    print("-"*70)
    for state, voltage in results:
        print(f"{state:<30} {voltage:<20}")
    print("="*70)
    print("Conclusion: Which control signal (if any) affects SIN?")
    print("            If none, SIN may be driven by the shift chain hardware itself,")
    print("            or the connection is floating/disconnected.")

    CLK, DATA, STB, OE = saved


def slowclk():
    # Test SIN (U7 pin 2) behavior during CLK pulses at different row selections.
    # Since row pins don't affect SIN when static, test if they matter when CLK is active.
    global CLK, DATA, STB, OE
    saved = (CLK, DATA, STB, OE)
    CLK, DATA, STB, OE = 27, 23, 17, 22
    for p in (CLK, STB, OE):
        GPIO.output(p, GPIO.HIGH)

    # Clear the shift register to start with known state
    send_clean([0] * 160)

    rows_to_test = int(input("How many different row selections to test (1-4) [2]: ") or 2)
    row_selections = []
    for _ in range(rows_to_test):
        r = int(input(f"Row address (0-7) [0]: ") or 0)
        row_selections.append(r)

    log = []
    for row_idx, row in enumerate(row_selections):
        set_row(row)
        print(f"\n{'='*70}")
        print(f"Row Selection {row_idx + 1}: address {row} (A0,A1,A2 = {row&1},{(row>>1)&1},{(row>>2)&1})")
        print(f"{'='*70}")

        for d in (1, 0):
            GPIO.output(DATA, GPIO.HIGH if d else GPIO.LOW)
            GPIO.output(STB, GPIO.LOW)
            data_state = "HIGH" if d else "LOW"
            print(f"\n--- DATA = {data_state} ---")

            for k in range(1, 4):
                input(f"Row {row}, DATA={data_state}, pulse {k} of 3. Press Enter to start...")
                GPIO.output(CLK, GPIO.LOW)
                time.sleep(0.2)
                active = input(f"  [CLK=LOW]  U7 pins 2, 3, 14 (e.g. 0 5 0): ").strip()
                GPIO.output(CLK, GPIO.HIGH)
                idle = input(f"  [CLK=HIGH] U7 pins 2, 3, 14 (e.g. 0 0 0): ").strip()
                log.append((row, data_state, k, active, idle))

            GPIO.output(STB, GPIO.HIGH)

    # Print summary
    print("\n" + "="*70)
    print("CLK PULSE TEST SUMMARY (testing SIN at different rows)")
    print("="*70)
    print(f"{'Row':<5} {'DATA':<6} {'Pulse':<6} {'CLK=LOW (p2 p3 p14)':<20} {'CLK=HIGH (p2 p3 p14)':<20}")
    print("-"*70)
    for row, data, pulse, active, idle in log:
        print(f"{row:<5} {data:<6} {pulse:<6} {active:<20} {idle:<20}")
    print("="*70)
    print("Analysis: Does SIN (p2) respond to CLK pulses?")
    print("          Does row selection affect the response?")
    print("          Compare p2 (SIN) behavior across different row addresses.")

    CLK, DATA, STB, OE = saved


def mapchain():
    # Send 4 key patterns to understand chain architecture: total length, bit-to-column mapping, color encoding.
    # HOLD each pattern visible for 3 seconds so you can observe and describe.
    # Use VERIFIED BASELINE pins: CLK=23, DATA=22, STB=27, OE=17
    global CLK, DATA, STB, OE
    saved = (CLK, DATA, STB, OE)
    # Already using baseline, so no remap needed
    GPIO.output(CLK, GPIO.HIGH)
    GPIO.output(STB, GPIO.HIGH)
    GPIO.output(OE, GPIO.LOW)  # Start with display off

    row = int(input("Which row to test (0-7) [7]: ") or 7)
    set_row(row)

    patterns = [
        ("All 1s (160 bits)", [1] * 160),
        ("Single 1 at position 0 (1 + 159 zeros)", [1] + [0] * 159),
        ("Single 1 at position 32 (32 zeros + 1 + 127 zeros)", [0] * 32 + [1] + [0] * 127),
        ("Alternating 10101010... (80 cycles)", [1, 0] * 80),
    ]

    print("\n" + "="*70)
    print("CHAIN ARCHITECTURE MAPPING - 4 Test Patterns")
    print("="*70)
    print("Each pattern will display for 3 seconds on row", row)
    print("Read the pattern while it's visible, then describe it.\n")

    results = []

    for pattern_name, bits in patterns:
        send_clean(bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"\nPattern: {pattern_name}")
        print(f"Bits sent: {len(bits)} total")
        print("-" * 70)
        print("DISPLAY IS NOW VISIBLE FOR 3 SECONDS - OBSERVE NOW!")
        
        time.sleep(3)
        
        print("Time's up. Describe what you saw.")
        # Ask user to describe
        observation = input("Panel-by-panel (1-8): describe which columns are lit and what colors. Enter: ").strip()
        results.append((pattern_name, observation))
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.5)

    # Print summary
    print("\n" + "="*70)
    print("CHAIN ARCHITECTURE MAPPING RESULTS")
    print("="*70)
    for pattern, observation in results:
        print(f"\n{pattern}:")
        print(f"  → {observation}")
    
    print("\n" + "="*70)
    print("Analysis questions:")
    print("  1. Which pattern lit the most columns? (reveals chain length)")
    print("  2. Which column was the single 1 at position 0? (reveals mapping)")
    print("  3. Which column was the single 1 at position 32? (confirms mapping)")
    print("  4. What was the alternating pattern? (reveals color encoding)")
    print("="*70)

    GPIO.output(OE, GPIO.LOW)
    CLK, DATA, STB, OE = saved


def clear():
    send([0] * 128)
    print("cleared")


def color_decoder():
    # Test individual bit combinations to decode the color encoding scheme.
    # Sends each pattern for 3 seconds at a time so you can observe the colors.
    
    row = int(input("Which row to test (0-7) [7]: ") or 7)
    set_row(row)
    
    # Test patterns: single bits and combinations
    # Format: (description, [bit pattern to repeat])
    # We'll send: 64 columns of [bit0, bit1, bit2, bit3, ...]
    patterns = [
        ("Bit 0 only", [1, 0, 0, 0] * 16),  # bit0 at columns 0,4,8,12,... (every 4th)
        ("Bit 1 only", [0, 1, 0, 0] * 16),  # bit1 at columns 1,5,9,13,...
        ("Bit 2 only", [0, 0, 1, 0] * 16),  # bit2 at columns 2,6,10,14,...
        ("Bit 3 only", [0, 0, 0, 1] * 16),  # bit3 at columns 3,7,11,15,...
        ("Bits 0+1", [1, 1, 0, 0] * 16),    # 0+1 at columns 0-1, 4-5, etc.
        ("Bits 0+2", [1, 0, 1, 0] * 16),    
        ("Bits 0+3", [1, 0, 0, 1] * 16),    
        ("Bits 1+2", [0, 1, 1, 0] * 16),    
        ("Bits 1+3", [0, 1, 0, 1] * 16),    
        ("Bits 2+3", [0, 0, 1, 1] * 16),    
        ("Bits 0+1+2", [1, 1, 1, 0] * 16),  
        ("Bits 0+1+3", [1, 1, 0, 1] * 16),  
        ("Bits 0+2+3", [1, 0, 1, 1] * 16),  
        ("Bits 1+2+3", [0, 1, 1, 1] * 16),  
        ("All bits 0+1+2+3", [1, 1, 1, 1] * 16),
    ]
    
    print("\n" + "="*70)
    print("COLOR DECODER - Bit Combination Test")
    print("="*70)
    print(f"Testing on row {row}")
    print("Each pattern displays for 3 seconds in a repeating 4-column cycle.")
    print("="*70)
    
    results = []
    
    for desc, bits in patterns:
        # Pad to 64 bits (8 panels × 8 LEDs)
        full_bits = bits[:64]
        
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"\n{desc}")
        print(f"Pattern (repeating): {bits[:4]}")
        print(f"Full 64-bit pattern:  {' '.join(map(str, full_bits))}")
        print("-" * 70)
        print("DISPLAY VISIBLE FOR 5 SECONDS - Let scrolling settle, then describe FINAL PATTERN.")
        
        time.sleep(5)
        
        print("Pattern has settled. Describe the FINAL STABLE colors you see.")
        observation = input("Panel-by-panel (1-8) describe: which columns are lit and what colors: ").strip()
        results.append((desc, observation))
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.3)
    
    # Print summary
    print("\n" + "="*70)
    print("COLOR DECODER RESULTS - Bit Mapping")
    print("="*70)
    for desc, observation in results:
        print(f"\n{desc}:")
        print(f"  → {observation}")
    
    print("\n" + "="*70)
    print("Analysis:")
    print("  1. Bit 0 alone → ?")
    print("  2. Bit 1 alone → YELLOW (confirmed)")
    print("  3. Bit 2 alone → ?")
    print("  4. Bit 3 alone → ?")
    print("  5. What colors appear for 2-bit and 3-bit combinations?")
    print("  6. Can you map each color to a unique bit combination?")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def pattern_verifier():
    # Test specific bit patterns to verify the encoding rules we discovered.
    # Send patterns that should produce predictable colors.
    
    row = int(input("Which row to test (0-7) [7]: ") or 7)
    set_row(row)
    
    # Based on our findings:
    # - Bit 0 alone → YELLOW (dominates)
    # - Bit 1 alone → YELLOW (simple)
    # - Bit 3 alone → complex mix
    # - Bits 1+3 → complex mix (bit 3 shows through)
    # - Bits 1+2+3 → complex mix with ALL RED in panel 4
    
    patterns = [
        ("All zeros (baseline, should be blank)", [0] * 64),
        ("All ones (all bits set)", [1] * 64),
        ("Bit 0 only (should be YELLOW)", [1, 0, 0, 0] * 16),
        ("Bit 1 only (should be YELLOW)", [0, 1, 0, 0] * 16),
        ("Bit 3 only (should be complex RED/GREEN/YELLOW mix)", [0, 0, 0, 1] * 16),
        ("Bits 1+3 (should enable bit 3 effects)", [0, 1, 0, 1] * 16),
        ("Bits 1+2+3 (should give complex mix with red panel 4)", [0, 1, 1, 1] * 16),
        ("Alternating: Bit 0 vs Bits 1+3", [1, 0, 0, 1] * 16),  # Alternates between bit-0-dominant and bit-3-enabled
    ]
    
    print("\n" + "="*70)
    print("PATTERN VERIFIER - Verify Encoding Rules")
    print("="*70)
    print(f"Testing on row {row}")
    print("Each pattern displays for 5 seconds.")
    print("="*70)
    
    results = []
    
    for desc, bits in patterns:
        full_bits = bits[:64]
        
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"\n{desc}")
        print(f"Bit pattern (repeating): {bits[:4]}")
        print(f"Full pattern:  {' '.join(map(str, full_bits))}")
        print("-" * 70)
        print("DISPLAY VISIBLE FOR 5 SECONDS - Observe the final settled pattern.")
        
        time.sleep(5)
        
        print("Pattern settled. Describe what you see.")
        observation = input("Panel-by-panel (1-8) describe: which columns are lit and what colors: ").strip()
        results.append((desc, observation))
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.3)
    
    # Print summary
    print("\n" + "="*70)
    print("PATTERN VERIFIER RESULTS")
    print("="*70)
    for desc, observation in results:
        print(f"\n{desc}:")
        print(f"  → {observation}")
    
    print("\n" + "="*70)
    print("Verification checklist:")
    print("  ✓ All zeros → blank or minimal")
    print("  ✓ All ones → specific pattern (all bits set)")
    print("  ✓ Bit 0 only → YELLOW")
    print("  ✓ Bit 1 only → YELLOW")
    print("  ✓ Bit 3 only → complex mix")
    print("  ✓ Bits 1+3 → different from bit 1 or 3 alone")
    print("  ✓ Bits 1+2+3 → RED in panel 4")
    print("  ✓ Alternating patterns → show transition between colors")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def production_test():
    # Production testing: Create intentional data patterns using the verified encoding scheme.
    # Allows testing specific display sequences and validating the encoding in action.
    
    row = int(input("Which row to test (0-7) [7]: ") or 7)
    set_row(row)
    
    patterns = [
        ("Fill entire row with YELLOW", [1, 0, 0, 0] * 16),  # Bit 0 only
        ("Fill entire row with YELLOW (alternative)", [0, 0, 0, 0] * 16),  # All zeros also gives yellow
        ("Complex colors (Bit 3 enabled by Bit 1)", [0, 1, 0, 1] * 16),  # Bits 1+3
        ("Red marker pattern (Bits 1+2+3)", [0, 1, 1, 1] * 16),  # All red in Panel 4
        ("Primarily RED (all bits set)", [1, 1, 1, 1] * 16),  # All bits 0+1+2+3
        ("Test pattern 1: Bit 0 blocks (should be yellow)", [1, 1, 1, 1] * 8 + [0, 1, 0, 1] * 8),  # Switch from all to Bits 1+3
        ("Test pattern 2: Gradient effect (all 0s to all 1s)", [0] * 16 + [1] * 16 + [0, 1, 0, 1] * 8),
        ("Test pattern 3: Repeating marker (Bits 1+2+3 every 16 columns)", [1, 0, 0, 0] * 4 + [0, 1, 1, 1] * 4 + [1, 0, 0, 0] * 4 + [0, 1, 1, 1] * 4),
    ]
    
    print("\n" + "="*70)
    print("PRODUCTION TEST - Real Data Patterns")
    print("="*70)
    print(f"Testing on row {row}")
    print("Each pattern displays for 5 seconds.")
    print("Use these patterns to verify display control in production.")
    print("="*70)
    
    results = []
    
    for desc, bits in patterns:
        full_bits = bits[:64]
        
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"\n{desc}")
        print(f"Bit pattern (first 16 bits):  {bits[:16]}")
        print(f"Full 64-bit pattern summary: {len([b for b in full_bits if b == 1])} ones, {len([b for b in full_bits if b == 0])} zeros")
        print("-" * 70)
        print("DISPLAY VISIBLE FOR 5 SECONDS - Observe the final settled pattern.")
        
        time.sleep(5)
        
        print("Pattern settled. Describe what you see.")
        observation = input("Panel-by-panel (1-8) describe: which columns are lit and what colors: ").strip()
        results.append((desc, observation))
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.3)
    
    # Print summary
    print("\n" + "="*70)
    print("PRODUCTION TEST RESULTS")
    print("="*70)
    for desc, observation in results:
        print(f"\n{desc}:")
        print(f"  → {observation}")
    
    print("\n" + "="*70)
    print("Production validation checklist:")
    print("  ✓ YELLOW patterns are consistent across all yellow tests")
    print("  ✓ RED marker (Bits 1+2+3) is identifiable in Panel 4")
    print("  ✓ Complex colors (Bits 1+3) show expected patterns")
    print("  ✓ Transitions between patterns are clean (no artifacts)")
    print("  ✓ All rows show consistent encoding")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def row_consistency_check():
    # Quick validation: test 3 key patterns on each row (0-7) to verify encoding consistency.
    # If Row 7 encoding works, we need to confirm all other rows follow the same rules.
    
    patterns = [
        ("Bit 0 only (YELLOW)", [1, 0, 0, 0] * 16),  # Should be all yellow
        ("Bits 1+3 (complex)", [0, 1, 0, 1] * 16),   # Should show red/green/yellow mix
        ("Bits 1+2+3 (red marker)", [0, 1, 1, 1] * 16),  # Should have all-red panel 4
    ]
    
    print("\n" + "="*70)
    print("ROW CONSISTENCY CHECK")
    print("="*70)
    print("Testing 3 key patterns on each row (0-7) to verify encoding is consistent.")
    print("If all rows match, encoding is row-independent and production-ready.")
    print("="*70)
    
    all_results = {}
    
    for row in range(8):
        set_row(row)
        all_results[row] = []
        
        print(f"\n{'='*70}")
        print(f"ROW {row}")
        print(f"{'='*70}")
        
        for pattern_name, bits in patterns:
            full_bits = bits[:64]
            
            send_clean(full_bits)
            GPIO.output(OE, GPIO.HIGH)
            
            print(f"\n  {pattern_name}")
            print(f"  Sending: {bits[:8]}...")
            print(f"  Visible for 3 seconds - observe carefully")
            
            time.sleep(3)
            
            GPIO.output(OE, GPIO.LOW)
            
            observation = input(f"  Result for Row {row}, Pattern '{pattern_name}': ").strip()
            all_results[row].append((pattern_name, observation))
            
            time.sleep(0.2)
    
    # Print summary
    print("\n" + "="*70)
    print("CONSISTENCY CHECK RESULTS")
    print("="*70)
    
    for row in range(8):
        print(f"\n--- ROW {row} ---")
        for pattern_name, observation in all_results[row]:
            print(f"  {pattern_name}:")
            print(f"    → {observation}")
    
    print("\n" + "="*70)
    print("VALIDATION CHECKLIST")
    print("="*70)
    print("Compare each row's results with Row 7 (our baseline):")
    print("  ✓ Bit 0 only → All yellow on all rows?")
    print("  ✓ Bits 1+3 → Complex mix on all rows?")
    print("  ✓ Bits 1+2+3 → All-red panel 4 on all rows?")
    print("\nIf all rows match Row 7 pattern, encoding is CONSISTENT.")
    print("If any row differs, there may be row-specific quirks or wiring issues.")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def row7_character_test():
    # Row 7 exploration: Try drawing and scrolling letters/characters.
    # Row 7 showed scrolling behavior—test if that can be used for text/animation display.
    
    row = 7  # Always use Row 7 for this test
    set_row(row)
    
    # Simple patterns to test: We'll create simple 4-bit encoding for letter shapes
    # Try different combinations to see if we can create recognizable patterns
    
    patterns = [
        ("Vertical bar (Bit 0 at columns 0,4,8...)", [1, 0, 0, 0] * 16),
        ("Vertical bar (Bit 1 at columns 1,5,9...)", [0, 1, 0, 0] * 16),
        ("Vertical bar (Bit 2 at columns 2,6,10...)", [0, 0, 1, 0] * 16),
        ("Vertical bar (Bit 3 at columns 3,7,11...)", [0, 0, 0, 1] * 16),
        ("Double bars (Bits 0+2 at columns 0,2,4,6...)", [1, 0, 1, 0] * 16),
        ("Letter H pattern (attempt)", [1, 0, 1, 0] * 8 + [1, 1, 1, 0] * 8),  # Left bar + middle + right bar
        ("Letter L pattern (attempt)", [1, 0, 0, 0] * 8 + [1, 1, 1, 1] * 8),  # Vertical then horizontal
        ("Scrolling dots (Bits 1+3)", [0, 1, 0, 1] * 16),
        ("Scrolling complex (all bits)", [1, 1, 1, 1] * 16),
        ("Custom pattern: user input", None),  # Will ask user
    ]
    
    print("\n" + "="*70)
    print("ROW 7 CHARACTER & LETTER DISPLAY TEST")
    print("="*70)
    print("Row 7 shows scrolling behavior. Test if we can use it for text/animation.")
    print("Each pattern displays for 5 seconds.")
    print("="*70)
    
    results = []
    
    for desc, bits in patterns:
        if bits is None:
            # Allow custom input
            custom_input = input(f"\nEnter custom 4-bit pattern (e.g., '1010' or '11001100...') or 'skip': ").strip()
            if custom_input.lower() == 'skip':
                continue
            # Convert input to bit array
            try:
                bits = [int(b) for b in custom_input if b in '01']
                if len(bits) == 0:
                    print("Invalid input, skipping.")
                    continue
                # Pad or truncate to 64 bits
                bits = (bits * ((64 // len(bits)) + 1))[:64]
                desc = f"Custom pattern: {custom_input[:20]}"
            except:
                print("Invalid input, skipping.")
                continue
        
        full_bits = bits[:64]
        
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"\n{desc}")
        print(f"Bit pattern (first 16): {bits[:16]}")
        print(f"Visible for 5 seconds - observe the display")
        print("(Watch for: recognizable letter shape, scrolling animation, text pattern)")
        
        time.sleep(5)
        
        GPIO.output(OE, GPIO.LOW)
        
        observation = input("What did you see? (shape, text, animation, colors): ").strip()
        results.append((desc, observation))
        
        time.sleep(0.3)
    
    # Print summary
    print("\n" + "="*70)
    print("ROW 7 CHARACTER TEST RESULTS")
    print("="*70)
    for desc, observation in results:
        print(f"\n{desc}:")
        print(f"  → {observation}")
    
    print("\n" + "="*70)
    print("Analysis:")
    print("  1. Can we create recognizable letter shapes on Row 7?")
    print("  2. Does scrolling behavior help create text animation?")
    print("  3. Can Row 7 be used for status/text display despite anomaly?")
    print("  4. Best bit pattern for Row 7 character display?")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def production_row_color_decoder():
    # Re-run full color decoder on Row 0 (representative of production rows 0-6).
    # Rows 0-6 show different encoding than Row 7, so we need the correct bit mappings.
    
    row = 0  # Test on Row 0 (represents Rows 0-6)
    set_row(row)
    
    patterns = [
        ("Bit 0 only", [1, 0, 0, 0] * 16),
        ("Bit 1 only", [0, 1, 0, 0] * 16),
        ("Bit 2 only", [0, 0, 1, 0] * 16),
        ("Bit 3 only", [0, 0, 0, 1] * 16),
        ("Bits 0+1", [1, 1, 0, 0] * 16),
        ("Bits 0+2", [1, 0, 1, 0] * 16),
        ("Bits 0+3", [1, 0, 0, 1] * 16),
        ("Bits 1+2", [0, 1, 1, 0] * 16),
        ("Bits 1+3", [0, 1, 0, 1] * 16),
        ("Bits 2+3", [0, 0, 1, 1] * 16),
        ("Bits 0+1+2", [1, 1, 1, 0] * 16),
        ("Bits 0+1+3", [1, 1, 0, 1] * 16),
        ("Bits 0+2+3", [1, 0, 1, 1] * 16),
        ("Bits 1+2+3", [0, 1, 1, 1] * 16),
        ("All bits 0+1+2+3", [1, 1, 1, 1] * 16),
    ]
    
    print("\n" + "="*70)
    print("PRODUCTION ROW COLOR DECODER - Row 0 (Rows 0-6 Baseline)")
    print("="*70)
    print("Full 15-bit combination test on Row 0 to establish production encoding.")
    print("Rows 0-6 show DIFFERENT encoding than Row 7, so this is essential.")
    print("Each pattern displays for 5 seconds.")
    print("="*70)
    
    results = []
    
    for desc, bits in patterns:
        full_bits = bits[:64]
        
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"\n{desc}")
        print(f"Pattern (repeating): {bits[:4]}")
        print(f"Full 64-bit pattern:  {' '.join(map(str, full_bits))}")
        print("-" * 70)
        print("DISPLAY VISIBLE FOR 5 SECONDS - Observe the final settled pattern.")
        
        time.sleep(5)
        
        print("Pattern settled. Describe the FINAL STABLE colors you see.")
        observation = input("Panel-by-panel (1-8) describe: which columns are lit and what colors: ").strip()
        results.append((desc, observation))
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.3)
    
    # Print summary
    print("\n" + "="*70)
    print("PRODUCTION ROW COLOR DECODER RESULTS")
    print("="*70)
    for desc, observation in results:
        print(f"\n{desc}:")
        print(f"  → {observation}")
    
    print("\n" + "="*70)
    print("Analysis:")
    print("  1. Bit 0 → ? (Row 7 had yellow, Row 0 had blank)")
    print("  2. Bit 1 → ?")
    print("  3. Bit 2 → ?")
    print("  4. Bit 3 → ? (Row 7 had complex mix, Row 0 had different pattern)")
    print("  5. What colors appear for 2-bit and 3-bit combinations?")
    print("  6. How does Row 0 encoding differ from Row 7?")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def production_scroll_test():
    # Test production encoding on rows 0-6 with scrolling using all bits set (Panel 4 RED).
    # All bits 0+1+2+3: Panel 4 ALL RED (rest YELLOW/GREEN with red component)
    
    print("\n" + "="*70)
    print("PRODUCTION SCROLL TEST - Rows 0-6 with All-Red Encoding (All bits)")
    print("="*70)
    print("Using all bits set: Panel 4 → ALL RED; Panels 1-3 → YELLOW; Panels 5-8 → GREEN")
    print("Testing scroll on rows 0-6 to verify consistency.")
    print("="*70)
    
    # All bits set pattern: creates maximum red on Panel 4
    # [1, 1, 1, 1] = bits 0, 1, 2, 3 all set
    
    test_rows = [0, 1, 2, 3, 4, 5, 6]  # All production rows
    scroll_speed = 0.1  # seconds between scroll steps
    num_scrolls = 32  # how many scroll positions to test
    
    for row in test_rows:
        print(f"\n--- Testing Row {row} ---")
        set_row(row)
        
        # Pattern: All bits set → [1, 1, 1, 1]
        # This creates: Panel 4 ALL RED, Panels 1-3 YELLOW, Panels 5-8 GREEN
        base_pattern = [1, 1, 1, 1]  # All bits 0, 1, 2, 3 set
        
        print(f"Sending base pattern (All bits): {base_pattern}")
        print("Expected: Panel 4 ALL RED, Panels 1-3 YELLOW, Panels 5-8 GREEN")
        
        # Test 1: Static pattern (no scroll)
        full_bits = base_pattern * 16  # 64 bits total (16 columns)
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print("Static pattern visible (2 seconds). Confirm Panel 4 is RED.")
        time.sleep(2)
        GPIO.output(OE, GPIO.LOW)
        
        observation = input(f"Row {row} - Confirm Panel 4 is RED? (y/n): ").strip().lower()
        if observation != 'y':
            print(f"⚠ Row {row} encoding mismatch! Red panel not found.")
            continue
        
        # Test 2: Scrolling pattern
        print(f"Scrolling on Row {row}...")
        for scroll_pos in range(num_scrolls):
            # Rotate the pattern to simulate scrolling
            rotated = base_pattern * 16
            # Circular shift
            rotated = rotated[scroll_pos % 64:] + rotated[:scroll_pos % 64]
            
            send_clean(rotated)
            GPIO.output(OE, GPIO.HIGH)
            time.sleep(scroll_speed)
            GPIO.output(OE, GPIO.LOW)
        
        print(f"✓ Row {row} scroll test complete")
        time.sleep(0.3)
    
    print("\n" + "="*70)
    print("SCROLL TEST SUMMARY")
    print("="*70)
    print("If all rows 0-6 showed Panel 4 in RED and scrolled smoothly,")
    print("then the all-red encoding is VALIDATED for rows 0-6.")
    print("="*70)
    GPIO.output(OE, GPIO.LOW)


def production_text_display():
    # Display scrolling text on rows 0-6 SIMULTANEOUSLY using all-red pattern.
    # First test: Show visible pattern to confirm display works
    # Then: Attempt bitmap-based text if basic pattern works
    
    print("\n" + "="*70)
    print("PRODUCTION TEXT DISPLAY - All-Red Test (Rows 0-6)")
    print("="*70)
    print("Testing text display on all rows simultaneously with all-red encoding.")
    print("="*70)
    
    test_rows = list(range(7))  # Rows 0-6
    scroll_speed = 0.08
    
    print(f"Test 1: Static pattern (All bits) on all rows - 2 seconds\n")
    
    # Test 1: Show static pattern first to verify display works
    # All bits set: Panel 4 RED, Panels 1-3 YELLOW, Panels 5-8 GREEN
    pattern = [1, 1, 1, 1] * 16
    for row in test_rows:
        set_row(row)
        send_clean(pattern)
        GPIO.output(OE, GPIO.HIGH)
    
    time.sleep(2)
    
    for row in test_rows:
        GPIO.output(OE, GPIO.LOW)
    
    print("Static pattern complete.")
    input("See Panel 4 RED on all rows? Press Enter to continue scrolling test...")
    
    print(f"\nTest 2: Scrolling pattern (All bits) on all rows - 32 frames\n")
    
    # Test 2: Scroll the pattern on all rows together
    # Key: send pattern ONCE, then rapidly cycle row selection while OE stays HIGH
    for scroll_pos in range(32):
        # Rotate pattern for scrolling
        rotated = pattern[scroll_pos % 64:] + pattern[:scroll_pos % 64]
        
        # Send pattern to shift registers ONCE at this scroll position
        GPIO.output(STB, GPIO.LOW)
        for b in rotated:
            GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
            GPIO.output(CLK, GPIO.HIGH)
            time.sleep(0.0001)
            GPIO.output(CLK, GPIO.LOW)
            time.sleep(0.0001)
        GPIO.output(STB, GPIO.HIGH)
        
        # Now keep OE HIGH and rapidly cycle through rows for multiplexing
        GPIO.output(OE, GPIO.HIGH)
        frame_start = time.time()
        
        # Multiplex rows while OE is on
        while time.time() - frame_start < scroll_speed:
            for row in test_rows:
                set_row(row)
                time.sleep(0.003)  # 3ms per row display
        
        GPIO.output(OE, GPIO.LOW)
    
    print("Scrolling pattern complete.")
    input("See smooth scrolling RED (Panel 4) on all rows? Press Enter...")
    
    print(f"\nTest 3: Simple text pattern - alternating on/off\n")
    
    # Test 3: Try a simple repeating pattern (not complex bitmap)
    # Use all bits for visible, Bits 0+0+0+0 for blank
    # Create a simple pattern: visible-blank-visible-blank-... repeating
    text_pattern_visible = [1, 1, 1, 1] * 8  # 32 bits visible (all red)
    text_pattern_blank = [0, 0, 0, 0] * 8    # 32 bits blank
    
    # Combine for 64 bits: visible half, blank half
    simple_text = text_pattern_visible + text_pattern_blank
    
    print("Sending: visible (32 bits all-red) + blank (32 bits) pattern")
    
    for scroll_pos in range(50):
        # Rotate for scrolling effect
        rotated = simple_text[scroll_pos % 64:] + simple_text[:scroll_pos % 64]
        
        # Send pattern to shift registers ONCE at this scroll position
        GPIO.output(STB, GPIO.LOW)
        for b in rotated:
            GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
            GPIO.output(CLK, GPIO.HIGH)
            time.sleep(0.0001)
            GPIO.output(CLK, GPIO.LOW)
            time.sleep(0.0001)
        GPIO.output(STB, GPIO.HIGH)
        
        # Now keep OE HIGH and rapidly cycle through rows for multiplexing
        GPIO.output(OE, GPIO.HIGH)
        frame_start = time.time()
        
        # Multiplex rows while OE is on
        while time.time() - frame_start < scroll_speed:
            for row in test_rows:
                set_row(row)
                time.sleep(0.003)  # 3ms per row display
        
        GPIO.output(OE, GPIO.LOW)
    
    print("\nSimple text pattern complete.")
    
    print("\n" + "="*70)
    print("TEXT DISPLAY TEST SUMMARY")
    print("="*70)
    print("Test 1: Static zones (should see RED/YELLOW/GREEN)")
    print("Test 2: Scrolling zones (should rotate smoothly)")
    print("Test 3: Alternating pattern (should see visible/blank areas)")
    print("\nAll rows display the same content simultaneously.")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


# Simple character patterns for 8-column display 
# Need 64 bits total (the display is 16 "4-bit units" wide, or we pad an 8-column pattern)
# Character patterns for static display
# LIMITATION DISCOVERED: Display driver only works with repeating [0,1,0,1] pattern
# Any variation (sparse patterns, different bit combinations, single bits) fails
# This suggests a hardware/firmware constraint in the LED driver that requires:
# - Exactly 4 bits per color unit
# - Exactly bits 1 and 3 set (Red + Blue = Magenta output)
# - Constant repetition across all columns
# Without fixing the driver, all character patterns display the same solid color
SIMPLE_CHARS = {
    'H': (
        [1, 1, 1, 1] * 16  # All bits set: Panel 4 is RED, others have red component
    ),
    'I': (
        [1, 1, 1, 1] * 16
    ),
    'O': (
        [1, 1, 1, 1] * 16
    ),
    'L': (
        [1, 1, 1, 1] * 16
    ),
    'E': (
        [1, 1, 1, 1] * 16
    ),
}


def hard_reset():
    """Hard reset: clear all pins to safe state."""
    print("HARD RESET...")
    GPIO.output(OE, GPIO.LOW)      # Disable output
    GPIO.output(CLK, GPIO.LOW)      # Clock low
    GPIO.output(DATA, GPIO.LOW)     # Data low  
    GPIO.output(STB, GPIO.LOW)      # Strobe low
    for p in ROW_PINS:
        GPIO.output(p, GPIO.LOW)    # All row pins low
    
    # Send pulse to clear register
    for _ in range(200):
        GPIO.output(CLK, GPIO.HIGH)
        GPIO.output(CLK, GPIO.LOW)
    
    # Extra: pulse STB to latch whatever's in the register
    GPIO.output(STB, GPIO.HIGH)
    time.sleep(0.001)
    GPIO.output(STB, GPIO.LOW)
    time.sleep(0.001)
    
    # Ensure OE is definitely LOW
    GPIO.output(OE, GPIO.LOW)
    
    print("Reset complete. All pins safe, registers cleared.\n")


def test_known_working_pattern():
    """Test with the EXACT pattern from Test 2 & 3 that showed visible output."""
    test_rows = list(range(8))
    
    # Hard reset first to ensure clean state
    hard_reset()
    
    print(f"\n{'='*70}")
    print("TEST: Known Working Pattern (from Test 2 & 3)")
    print(f"{'='*70}")
    print("Using pattern: [0, 1, 0, 1] * 16 (64 bits)")
    print("This is the EXACT pattern that displayed blanking/scrolling squares")
    print(f"{'='*70}\n")
    
    # Exact pattern that worked before
    pattern = [0, 1, 0, 1] * 16
    
    print(f"Pattern length: {len(pattern)} bits")
    print(f"Pattern: {pattern}")
    print(f"Sending with send_clean()...")
    
    # Use send_clean like Test 2 & 3 did
    send_clean(pattern)
    
    print("Pattern loaded. Display ON for 5 seconds...")
    
    GPIO.output(OE, GPIO.HIGH)
    start_time = time.time()
    
    # Multiplex rows
    while time.time() - start_time < 5:
        for row in test_rows:
            set_row(row)
            time.sleep(0.010)  # 10ms per row (increased for brightness)
    
    GPIO.output(OE, GPIO.LOW)
    
    print("Display OFF. If you saw a square blanking pattern, the display is working!")
    print("Then character test should also work.")


def test_h_pattern_vs_working():
    """Compare H pattern with working pattern to debug why nothing displays."""
    test_rows = list(range(8))
    
    # Hard reset first
    hard_reset()
    
    print(f"\n{'='*70}")
    print("DEBUG: H Pattern vs Working Pattern Comparison")
    print(f"{'='*70}\n")
    
    # Working pattern
    working = [0, 1, 0, 1] * 16
    print(f"Working pattern (from option 26b):")
    print(f"  Length: {len(working)}, Ones: {sum(working)}")
    print(f"  Pattern: {working}\n")
    
    # H pattern
    h_pattern = list(SIMPLE_CHARS['H'])
    print(f"H pattern (from SIMPLE_CHARS):")
    print(f"  Length: {len(h_pattern)}, Ones: {sum(h_pattern)}")
    print(f"  Pattern: {h_pattern}\n")
    
    # Test 1: Send working pattern
    print("TEST 1: Sending WORKING pattern for 3 seconds...")
    send_clean(working)
    GPIO.output(OE, GPIO.HIGH)
    start_time = time.time()
    while time.time() - start_time < 3:
        for row in test_rows:
            set_row(row)
            time.sleep(0.010)  # 10ms per row (increased for brightness)
    GPIO.output(OE, GPIO.LOW)
    print("TEST 1 complete. Did you see RED/YELLOW/GREEN zones?\n")
    
    time.sleep(1)
    
    # Test 2: Send H pattern
    print("TEST 2: Sending H pattern for 3 seconds...")
    send_clean(h_pattern)
    GPIO.output(OE, GPIO.HIGH)
    start_time = time.time()
    while time.time() - start_time < 3:
        for row in test_rows:
            set_row(row)
            time.sleep(0.010)  # 10ms per row (increased for brightness)
    GPIO.output(OE, GPIO.LOW)
    print("TEST 2 complete. Did you see an H shape?\n")


def test_row7_isolation():
    """Isolate whether row 7 causes Panel Four alternation."""
    hard_reset()
    
    print(f"\n{'='*70}")
    print("DEBUG: Row 7 Isolation Test")
    print(f"{'='*70}\n")
    
    pattern = [0, 1, 0, 1] * 16
    print(f"Pattern: {pattern}\n")
    
    # Test 1: Rows 0-6 only (original range)
    print("TEST 1: Rows 0-6 only (5 seconds)...")
    test_rows_1 = list(range(7))
    send_clean(pattern)
    GPIO.output(OE, GPIO.HIGH)
    start_time = time.time()
    while time.time() - start_time < 5:
        for row in test_rows_1:
            set_row(row)
            time.sleep(0.010)
    GPIO.output(OE, GPIO.LOW)
    print("TEST 1 complete. Check Panel Four status.\n")
    
    time.sleep(1)
    
    # Test 2: Rows 0-7 (with row 7)
    print("TEST 2: Rows 0-7 (with row 7) - 5 seconds...")
    test_rows_2 = list(range(8))
    send_clean(pattern)
    GPIO.output(OE, GPIO.HIGH)
    start_time = time.time()
    while time.time() - start_time < 5:
        for row in test_rows_2:
            set_row(row)
            time.sleep(0.010)
    GPIO.output(OE, GPIO.LOW)
    print("TEST 2 complete. Check Panel Four status.\n")
    print("Compare: Does Panel Four behave differently between Test 1 and Test 2?")


# Row-based character definitions: each element True/False for rows 0-7
ROW_BASED_CHARS = {
    'I': [False, True, True, True, True, True, True, False],      # Vertical bar
    'O': [True, True, False, False, False, False, True, True],    # Top and bottom (O-shape)
    'U': [True, False, False, False, False, False, True, True],   # U-shape (sides + bottom)
    'T': [True, True, True, True, False, False, False, False],    # T-shape (top heavy)
    'L': [True, True, True, True, True, True, True, True],        # Vertical line (L simplified)
    'H': [True, False, True, False, True, False, True, True],     # H-shape (alternating + solid bottom)
    'C': [True, True, False, False, False, False, True, True],    # C-shape (top/middle/bottom rows)
    'A': [False, True, True, True, True, True, True, False],      # A-shape (vertical with notch)
}


def display_row_based_character(char='I', duration=5):
    """Display character using row-based selection (rows ON/OFF with [0,1,0,1] pattern).
    
    Since the LED driver only accepts [0,1,0,1] pattern, we create letter shapes
    by selectively enabling specific rows at high speed (persistence of vision).
    
    Args:
        char: Single character key ('I', 'O', 'U', 'T', 'L', 'H', 'C', 'A')
        duration: Display duration in seconds
    """
    hard_reset()
    
    char = char.upper()
    if char not in ROW_BASED_CHARS:
        print(f"Character '{char}' not in ROW_BASED_CHARS.")
        print(f"Available: {', '.join(ROW_BASED_CHARS.keys())}")
        return
    
    row_pattern = ROW_BASED_CHARS[char]
    active_rows = [i for i, is_on in enumerate(row_pattern) if is_on]
    
    print(f"\n{'='*70}")
    print(f"Row-Based Character Display: '{char}'")
    print(f"{'='*70}")
    print(f"Row pattern: {row_pattern}")
    print(f"Active rows: {active_rows}")
    print(f"Display duration: {duration} seconds\n")
    
    # Send the [0,1,0,1] pattern
    pattern = [0, 1, 0, 1] * 16
    send_clean(pattern)
    
    # Enable output
    GPIO.output(OE, GPIO.HIGH)
    print(f"Displaying '{char}'...")
    
    start_time = time.time()
    while time.time() - start_time < duration:
        # Cycle through only the active rows
        for row in active_rows:
            set_row(row)
            time.sleep(0.002)  # 2ms per row - much faster for stable appearance
    
    GPIO.output(OE, GPIO.LOW)
    print(f"Display complete!")


def row_based_character_interactive():
    """Interactive row-based character display."""
    print(f"\nAvailable characters: {', '.join(ROW_BASED_CHARS.keys())}")
    char = input("Enter a character (default 'I'): ").strip()
    if not char:
        char = 'I'
    char = char[0].upper()
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    display_row_based_character(char, duration)


def test_single_pixel_patterns():
    """Test various single-pixel and sparse patterns to map driver constraints."""
    hard_reset()
    
    print(f"\n{'='*70}")
    print("SINGLE PIXEL TEST: Attempting to light individual pixels")
    print(f"{'='*70}\n")
    
    # Test cases: (name, pattern_list)
    test_patterns = [
        ("WORKING: [0,1,0,1]*16", [0,1,0,1]*16),
        
        # Single pixel attempts (each column, one bit ON)
        ("Col 0: [1,0,0,0]*16", [1,0,0,0]*16),
        ("Col 1: [0,1,0,0]*16", [0,1,0,0]*16),
        ("Col 2: [0,0,1,0]*16", [0,0,1,0]*16),
        ("Col 3: [0,0,0,1]*16", [0,0,0,1]*16),
        
        # Double pixel
        ("Cols 0+1: [1,1,0,0]*16", [1,1,0,0]*16),
        ("Cols 0+2: [1,0,1,0]*16", [1,0,1,0]*16),
        ("Cols 0+3: [1,0,0,1]*16", [1,0,0,1]*16),
        
        # Alternating patterns
        ("Cols 0+2: [1,0,1,0]*16", [1,0,1,0]*16),
        ("Cols 1+3: [0,1,0,1]*16", [0,1,0,1]*16),  # This works
        
        # Half patterns
        ("Left half [1]*8+[0]*8", [1]*8+[0]*8),
        ("Right half [0]*8+[1]*8", [0]*8+[1]*8),
        
        # Sparse patterns
        ("Every other: [1,0]*32", [1,0]*32),
        ("Triple: [1,0,0]*21+[1]", [1,0,0]*21+[1]),
    ]
    
    results = []
    
    for name, pattern in test_patterns:
        try:
            print(f"Testing: {name}")
            print(f"  Pattern: {pattern[:8]}... (len={len(pattern)})")
            
            send_clean(pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            # Display for 2 seconds on a single row
            start = time.time()
            while time.time() - start < 2:
                set_row(0)  # Test on row 0
                time.sleep(0.01)
            
            GPIO.output(OE, GPIO.LOW)
            
            # Ask user what they saw
            result = input("  Did you see pixels light up? (y/n): ").strip().lower()
            worked = result == 'y'
            results.append((name, worked))
            print(f"  Result: {'✓ YES' if worked else '✗ NO'}\n")
            
            time.sleep(1)
            
        except Exception as e:
            print(f"  Error: {e}")
            results.append((name, False))
            GPIO.output(OE, GPIO.LOW)
            print()
    
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY OF RESULTS:")
    print(f"{'='*70}\n")
    for name, worked in results:
        status = "✓ WORKS" if worked else "✗ FAILS"
        print(f"{status}: {name}")
    
    working_patterns = [name for name, worked in results if worked]
    print(f"\nWorking patterns: {len(working_patterns)}")
    if working_patterns:
        for pattern in working_patterns:
            print(f"  - {pattern}")


# ENCODING DISCOVERY (from option 32 exhaustive test):
# Bit 0 is ENABLE bit (0=off, 1=on)
# Patterns 0-7 all blank (bit 0 = 0)
# Patterns 8-15 all produce output (bit 0 = 1)
# Remaining bits control color/pixel layout

PATTERN_ENCODING = {
    0:  ([0,0,0,0], "BLANK"),
    1:  ([0,0,0,0], "BLANK"),
    2:  ([0,0,0,0], "BLANK"),
    3:  ([0,0,0,0], "BLANK"),
    4:  ([0,0,0,0], "BLANK"),
    5:  ([0,0,0,0], "BLANK"),
    6:  ([0,0,0,0], "BLANK"),
    7:  ([0,0,0,0], "BLANK"),
    8:  ([1,0,0,0], "RED/BLANK alternating + yellow/green mix"),
    9:  ([1,0,0,1], "RED/GREEN alternating + yellow/blank"),
    10: ([0,1,0,1], "RED (panels 1-3) + YELLOW (panel 4) + GREEN (rest)"),
    11: ([1,1,0,1], "RED/YELLOW mix across panels"),
    12: ([0,0,1,1], "YELLOW/BLANK + yellow/green"),
    13: ([1,0,1,1], "YELLOW/GREEN + red/blank"),
    14: ([0,1,1,1], "YELLOW/RED alternating + ALL YELLOW"),
    15: ([1,1,1,1], "ALL YELLOW/RED alternating"),
}

PREDEFINED_PATTERN_CHARS = {
    'I': [0, 10, 10, 10, 10, 10, 10, 0],  # Vertical bar using pattern 10
    'L': [10, 10, 10, 10, 10, 10, 15, 15],  # L-shape
    'T': [15, 15, 15, 10, 10, 10, 10, 10],  # T-shape
    'H': [10, 10, 15, 10, 10, 10, 10, 10],  # H with bar in middle
    'O': [15, 10, 10, 10, 10, 10, 10, 15],  # O-shape (top and bottom)
    'U': [10, 10, 10, 10, 10, 10, 15, 15],  # U-shape
}


def display_pattern_based_character(char='I', duration=5):
    """Display character using per-row pattern variation.
    
    Each row gets a specific 4-bit pattern (8-15 for visible, 0-7 for blank).
    This creates readable character shapes with varied colors per row.
    
    Args:
        char: Character key from PREDEFINED_PATTERN_CHARS
        duration: Display duration in seconds
    """
    hard_reset()
    
    char = char.upper()
    if char not in PREDEFINED_PATTERN_CHARS:
        print(f"Character '{char}' not in PREDEFINED_PATTERN_CHARS.")
        print(f"Available: {', '.join(PREDEFINED_PATTERN_CHARS.keys())}")
        return
    
    row_patterns = PREDEFINED_PATTERN_CHARS[char]
    
    print(f"\n{'='*70}")
    print(f"Pattern-Based Character: '{char}'")
    print(f"{'='*70}")
    print(f"Row patterns (by pattern number): {row_patterns}")
    print(f"Display duration: {duration} seconds\n")
    
    for row_idx, pattern_num in enumerate(row_patterns):
        pattern_bits, description = PATTERN_ENCODING[pattern_num]
        print(f"Row {row_idx}: Pattern {pattern_num} {pattern_bits} - {description}")
    
    print()
    
    start_time = time.time()
    
    while time.time() - start_time < duration:
        # Cycle through each row with its specific pattern
        for row_idx, pattern_num in enumerate(row_patterns):
            pattern_bits, _ = PATTERN_ENCODING[pattern_num]
            pattern = pattern_bits * 16  # Repeat to fill 64-bit register
            
            send_clean(pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            set_row(row_idx)
            time.sleep(0.05)  # 50ms per row
            
            GPIO.output(OE, GPIO.LOW)
    
    print(f"Display complete!")


def pattern_based_character_interactive():
    """Interactive pattern-based character display."""
    print(f"\nAvailable characters: {', '.join(PREDEFINED_PATTERN_CHARS.keys())}")
    char = input("Enter a character (default 'I'): ").strip()
    if not char:
        char = 'I'
    char = char[0].upper()
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    display_pattern_based_character(char, duration)


# BITMAP-BASED CHARACTER DISPLAY (Option 34)
# Key insight: The 64-bit shift register can store 8 pixels per row (8 columns of 1 bit each).
# Instead of repeating a 4-bit pattern 16 times, we use 8 bits per pixel position:
# bit_i = 1 means pixel i is ON, 0 means pixel i is OFF.
# Different rows can have different bitmap patterns independently!

BITMAP_FONT = {
    'I': [
        [1, 1, 1, 1, 1, 1, 1, 1],  # Row 0: full bar
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 1: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 2: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 3: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 4: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 5: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 6: center
        [1, 1, 1, 1, 1, 1, 1, 1],  # Row 7: full bar
    ],
    'L': [
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 0: left
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 1: left
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 2: left
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 3: left
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 4: left
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 5: left
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 6: left
        [1, 1, 1, 1, 1, 1, 1, 1],  # Row 7: bottom bar
    ],
    'T': [
        [1, 1, 1, 1, 1, 1, 1, 1],  # Row 0: top bar
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 1: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 2: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 3: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 4: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 5: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 6: center
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 7: center
    ],
    'H': [
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 0: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 1: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 2: left and right
        [1, 1, 1, 1, 1, 1, 1, 1],  # Row 3: middle bar
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 4: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 5: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 6: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 7: left and right
    ],
    'O': [
        [0, 1, 1, 1, 1, 1, 1, 0],  # Row 0: top
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 1: sides
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 2: sides
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 3: sides
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 4: sides
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 5: sides
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 6: sides
        [0, 1, 1, 1, 1, 1, 1, 0],  # Row 7: bottom
    ],
    'U': [
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 0: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 1: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 2: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 3: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 4: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 5: left and right
        [1, 0, 0, 0, 0, 0, 0, 1],  # Row 6: left and right
        [0, 1, 1, 1, 1, 1, 1, 0],  # Row 7: bottom
    ],
}


def display_bitmap_character(char='I', duration=5):
    """Display character using 8-pixel bitmap per row.
    
    Each row gets an 8-bit bitmap where each bit represents a column pixel.
    1 = pixel ON, 0 = pixel OFF. This creates true character shapes!
    
    Args:
        char: Character key from BITMAP_FONT
        duration: Display duration in seconds
    """
    hard_reset()
    
    char = char.upper()
    if char not in BITMAP_FONT:
        print(f"Character '{char}' not in BITMAP_FONT.")
        print(f"Available: {', '.join(BITMAP_FONT.keys())}")
        return
    
    bitmap_rows = BITMAP_FONT[char]
    
    print(f"\n{'='*70}")
    print(f"Bitmap-Based Character: '{char}'")
    print(f"{'='*70}")
    print(f"Display duration: {duration} seconds\n")
    
    for row_idx, bitmap in enumerate(bitmap_rows):
        bitmap_str = ''.join(['█' if bit else '░' for bit in bitmap])
        print(f"Row {row_idx}: {bitmap_str} {bitmap}")
    
    print()
    
    start_time = time.time()
    
    while time.time() - start_time < duration:
        # Cycle through each row with its bitmap
        for row_idx, bitmap in enumerate(bitmap_rows):
            # Convert 8-bit bitmap to 64-bit pattern by repeating each bit 8 times
            # This fills all 8 columns with the same pixel state
            pattern = []
            for bit in bitmap:
                pattern.extend([bit] * 8)  # Each pixel repeated 8 times across columns
            
            send_clean(pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            set_row(row_idx)
            time.sleep(0.05)  # 50ms per row
            
            GPIO.output(OE, GPIO.LOW)
    
    print(f"Display complete!")


def bitmap_character_interactive():
    """Interactive bitmap-based character display."""
    print(f"\nAvailable characters: {', '.join(BITMAP_FONT.keys())}")
    char = input("Enter a character (default 'I'): ").strip()
    if not char:
        char = 'I'
    char = char[0].upper()
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    display_bitmap_character(char, duration)


# DIAGNOSTIC: Map pixel-to-bit layout (Option 35)
def pixel_mapping_diagnostic():
    """Discover the actual pixel-to-bit mapping on the display.
    
    Tests individual bit positions to see which pixels light up.
    Helps understand the physical layout and panel organization.
    """
    hard_reset()
    
    print(f"\n{'='*70}")
    print("PIXEL MAPPING DIAGNOSTIC - Test each bit position")
    print(f"{'='*70}\n")
    
    print("Testing one bit at a time to map which pixel lights up...")
    print("Watch carefully and describe which pixel lights and where it is.\n")
    
    for bit_pos in range(64):
        # Create a pattern with only one bit set
        pattern = [1 if i == bit_pos else 0 for i in range(64)]
        
        print(f"Bit {bit_pos:2d}: ", end="", flush=True)
        
        send_clean(pattern)
        GPIO.output(OE, GPIO.HIGH)
        
        set_row(0)
        time.sleep(0.3)  # Hold for 300ms so user can observe
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.2)  # Pause between tests
        
        if (bit_pos + 1) % 8 == 0:
            print("(end of group)")
        else:
            print()
    
    print(f"\nDiagnostic complete!")
    print("Please describe which pixels lit and their positions (top-left=0, top-right=7, etc.)")


def pixel_mapping_interactive():
    """Run pixel mapping diagnostic and collect user observations."""
    input("Press Enter to start pixel mapping diagnostic...")
    pixel_mapping_diagnostic()
    
    print(f"\n{'='*70}")
    print("OBSERVATIONS")
    print(f"{'='*70}")
    print("Which bit positions correspond to which pixels?")
    print("Format: 'Bit X lights pixel at [position/panel/location]'")
    print()
    
    observations = []
    while True:
        obs = input("Enter observation (or 'done'): ").strip()
        if obs.lower() == 'done':
            break
        if obs:
            observations.append(obs)
    
    if observations:
        print(f"\nObservations recorded:")
        for obs in observations:
            print(f"  - {obs}")
    
    return observations


# DIAGNOSTIC: Simpler pixel mapping using 4-bit repeating patterns (Option 35B)
def simple_pixel_mapping():
    """Test bit positions using 4-bit repeating patterns.
    
    Instead of individual bits, use patterns like [1,0,0,0]*16, [0,1,0,0]*16, etc.
    This may match how the driver expects data.
    """
    hard_reset()
    
    print(f"\n{'='*70}")
    print("SIMPLE PIXEL MAPPING - Using 4-bit repeating patterns")
    print(f"{'='*70}\n")
    
    print("Testing each bit position in a repeating 4-bit pattern...")
    print("Pattern format: [bit0, bit1, bit2, bit3] repeated 16 times\n")
    
    for bit_pos in range(4):
        # Create a 4-bit pattern with only one bit set
        base_pattern = [1 if i == bit_pos else 0 for i in range(4)]
        pattern = base_pattern * 16  # Repeat to fill 64 bits
        
        print(f"Testing bit {bit_pos}: {base_pattern} * 16")
        print(f"Full pattern: {pattern[:8]}... (and repeating)")
        
        send_clean(pattern)
        GPIO.output(OE, GPIO.HIGH)
        
        set_row(0)
        time.sleep(0.5)  # Hold for 500ms
        
        GPIO.output(OE, GPIO.LOW)
        time.sleep(0.3)
        
        print("What did you see? (press Enter to continue)\n")
        input()
    
    print(f"Simple mapping test complete!")


def simple_pixel_mapping_interactive():
    """Run simple pixel mapping with user observation."""
    input("Press Enter to start simple pixel mapping test...")
    
    hard_reset()
    
    print(f"\n{'='*70}")
    print("SIMPLE PIXEL MAPPING TEST")
    print(f"{'='*70}\n")
    
    print("I will test 4 different bit positions (0, 1, 2, 3)")
    print("Each will be repeated 16 times to fill the 64-bit register")
    print("Each test shows for 500ms on Row 0\n")
    
    observations = {}
    
    for bit_pos in range(4):
        # Create a 4-bit pattern with only one bit set
        base_pattern = [1 if i == bit_pos else 0 for i in range(4)]
        pattern = base_pattern * 16
        
        print(f"\n{'='*50}")
        print(f"BIT {bit_pos}: {base_pattern} * 16")
        print(f"{'='*50}")
        
        send_clean(pattern)
        GPIO.output(OE, GPIO.HIGH)
        
        set_row(0)
        time.sleep(0.5)
        
        GPIO.output(OE, GPIO.LOW)
        
        obs = input("\nDescribe what you saw (or 'nothing'): ").strip()
        if obs:
            observations[bit_pos] = obs
    
    print(f"\n{'='*70}")
    print("OBSERVATIONS SUMMARY")
    print(f"{'='*70}")
    for bit_pos in range(4):
        if bit_pos in observations:
            print(f"Bit {bit_pos}: {observations[bit_pos]}")
        else:
            print(f"Bit {bit_pos}: (no observation)")
    
    return observations


# CORRECTED BITMAP DISPLAY (Option 36)
# KEY DISCOVERY: Bit 3 (MSB) is the ENABLE bit!
# - Bit 3 = 0: Blank
# - Bit 3 = 1: Visible output
# - Bits 0, 1, 2: Control colors/pixel layout
#
# To create a 1-pixel-ON bitmap, we need: [0,0,0,1] * 16
# To create a pixel OFF in an otherwise ON row, we need: [0,0,0,0]

BITMAP_FONT_CORRECTED = {
    'I': [
        [0,0,0,1] * 2 + [0,0,0,0] * 2 + [0,0,0,1] * 2,  # Row 0: pattern for top bar
        [0,0,0,0] * 2 + [0,0,0,1] * 2 + [0,0,0,0] * 2,  # Row 1: pattern for center
        [0,0,0,0] * 2 + [0,0,0,1] * 2 + [0,0,0,0] * 2,  # Row 2: center
        [0,0,0,0] * 2 + [0,0,0,1] * 2 + [0,0,0,0] * 2,  # Row 3: center
        [0,0,0,0] * 2 + [0,0,0,1] * 2 + [0,0,0,0] * 2,  # Row 4: center
        [0,0,0,0] * 2 + [0,0,0,1] * 2 + [0,0,0,0] * 2,  # Row 5: center
        [0,0,0,0] * 2 + [0,0,0,1] * 2 + [0,0,0,0] * 2,  # Row 6: center
        [0,0,0,1] * 2 + [0,0,0,0] * 2 + [0,0,0,1] * 2,  # Row 7: pattern for bottom bar
    ],
}

def display_corrected_bitmap_character(char='I', duration=5):
    """Display character using CORRECTED bit 3 enable logic.
    
    Key correction: Bit 3 is the ENABLE bit (not bit 0):
    - [0,0,0,1] * N = enabled pixels
    - [0,0,0,0] * N = disabled pixels
    
    Args:
        char: Character key from BITMAP_FONT_CORRECTED
        duration: Display duration in seconds
    """
    hard_reset()
    
    char = char.upper()
    if char not in BITMAP_FONT_CORRECTED:
        print(f"Character '{char}' not in BITMAP_FONT_CORRECTED.")
        print(f"Available: {', '.join(BITMAP_FONT_CORRECTED.keys())}")
        return
    
    patterns = BITMAP_FONT_CORRECTED[char]
    
    print(f"\n{'='*70}")
    print(f"CORRECTED Bitmap Character: '{char}'")
    print(f"{'='*70}")
    print(f"Display duration: {duration} seconds")
    print(f"Note: Using Bit 3 = ENABLE (1=on, 0=off)\n")
    
    for row_idx, pattern in enumerate(patterns):
        # Count how many 4-bit groups are [0,0,0,1] vs [0,0,0,0]
        on_count = sum(1 for i in range(0, len(pattern), 4) if pattern[i:i+4] == [0,0,0,1])
        off_count = sum(1 for i in range(0, len(pattern), 4) if pattern[i:i+4] == [0,0,0,0])
        status = "█" * on_count + "░" * off_count if (on_count + off_count) > 0 else "?"
        print(f"Row {row_idx}: {on_count} ON, {off_count} OFF  →  {status}")
    
    print()
    
    start_time = time.time()
    
    while time.time() - start_time < duration:
        # Cycle through each row with its corrected pattern
        for row_idx, pattern in enumerate(patterns):
            send_clean(pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            set_row(row_idx)
            time.sleep(0.05)  # 50ms per row
            
            GPIO.output(OE, GPIO.LOW)
    
    print(f"Display complete!")


def corrected_bitmap_character_interactive():
    """Interactive corrected bitmap character display."""
    print(f"\nAvailable characters: {', '.join(BITMAP_FONT_CORRECTED.keys())}")
    char = input("Enter a character (default 'I'): ").strip()
    if not char:
        char = 'I'
    char = char[0].upper()
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    display_corrected_bitmap_character(char, duration)


# PANEL MAPPING DIAGNOSTIC (Option 37)
# Discover which bits control which panels
def panel_mapping_diagnostic():
    """Discover which 8-bit segments control which panels.
    
    Tests each panel individually to understand the 64-bit layout:
    - Bits 0-7 control panel ?
    - Bits 8-15 control panel ?
    - etc.
    """
    hard_reset()
    
    print(f"\n{'='*70}")
    print("PANEL MAPPING DIAGNOSTIC - Discover bit-to-panel layout")
    print(f"{'='*70}\n")
    
    print("Testing 8-bit segments: each tests one panel's worth of bits")
    print("Bit 3 must be set to 1 for visibility (from Option 35B)\n")
    
    # Test each 8-bit segment with Bit 3 = 1
    for segment_num in range(8):
        print(f"\n{'='*50}")
        print(f"Segment {segment_num} (Bits {segment_num*8}-{segment_num*8+7})")
        print(f"{'='*50}")
        
        # Create pattern with only Bit 3 set in this segment
        pattern = [0] * 64
        for i in range(segment_num * 8, (segment_num + 1) * 8):
            if (i % 4) == 3:  # Set only Bit 3 in each 4-bit group
                pattern[i] = 1
        
        # Also set bit 3 for all other segments to see full output
        for i in range(64):
            if (i % 4) == 3:
                pattern[i] = 1
        
        # Only leave segment in question modified; zero out bit 3 for others
        for i in range(64):
            if i < segment_num * 8 or i >= (segment_num + 1) * 8:
                if (i % 4) == 3:
                    pattern[i] = 0
        
        print(f"Pattern: {pattern}")
        
        send_clean(pattern)
        GPIO.output(OE, GPIO.HIGH)
        
        set_row(0)
        time.sleep(0.5)
        
        GPIO.output(OE, GPIO.LOW)
        
        obs = input("\nWhich panels light up? (e.g., '1,2,3' or 'just 4'): ").strip()
        print()
    
    print(f"Panel mapping test complete!")


def panel_mapping_interactive():
    """Run panel mapping diagnostic."""
    input("Press Enter to start panel mapping diagnostic...")
    panel_mapping_diagnostic()


# BIT-LEVEL PATTERN MAPPING (Option 38)
# Now that we know only bits 56-63 matter (8 bits total),
# test which specific 4-bit patterns light which pixels

def pattern_to_bit_mapping():
    """Test each 4-bit pattern in the active region (bits 56-63).
    
    We now know:
    - Bits 56-59: Controls Panel 1
    - Bits 60-63: Controls Panels 4-8
    
    Test all 16 possible 4-bit patterns to see pixel distributions.
    """
    hard_reset()
    
    print(f"\n{'='*70}")
    print("ACTIVE BITS PATTERN MAPPING (Bits 56-63 only)")
    print(f"{'='*70}\n")
    
    print("Testing all 16 possible 4-bit patterns in the active region")
    print("Bits 56-59 → Panel 1 | Bits 60-63 → Panels 4-8\n")
    
    observations = {}
    
    # Test each of the 16 possible 4-bit patterns in BOTH active regions
    for pattern_num in range(16):
        # Create 4-bit pattern
        pattern_bits = [(pattern_num >> (3-i)) & 1 for i in range(4)]
        
        print(f"\nPattern {pattern_num:2d}: {pattern_bits}")
        print("-" * 50)
        
        # Build full 64-bit register:
        # Bits 0-55: all zeros (unused)
        # Bits 56-59: test pattern
        # Bits 60-63: same test pattern
        full_pattern = [0] * 56 + pattern_bits + pattern_bits
        
        send_clean(full_pattern)
        GPIO.output(OE, GPIO.HIGH)
        
        set_row(0)
        time.sleep(0.5)
        
        GPIO.output(OE, GPIO.LOW)
        
        print("What do you see?")
        print("  Panel 1: (describe)")
        panel1_obs = input("  Panel 1: ").strip()
        
        print("  Panels 4-8: (describe)")
        panel_rest_obs = input("  Panels 4-8: ").strip()
        
        observations[pattern_num] = {
            'pattern': pattern_bits,
            'panel1': panel1_obs,
            'panels4-8': panel_rest_obs
        }
    
    print(f"\n{'='*70}")
    print("PATTERN MAPPING SUMMARY")
    print(f"{'='*70}\n")
    
    for pattern_num in sorted(observations.keys()):
        obs = observations[pattern_num]
        print(f"Pattern {pattern_num} {obs['pattern']}:")
        print(f"  Panel 1:    {obs['panel1']}")
        print(f"  Panels 4-8: {obs['panels4-8']}\n")
    
    return observations


def pattern_to_bit_mapping_interactive():
    """Run pattern-to-bit mapping test."""
    input("Press Enter to start pattern mapping (16 patterns)...")
    pattern_to_bit_mapping()


# SINGLE-PANEL CHARACTER DISPLAY (Option 39)
# Now that we understand the pattern-to-output mapping:
# - Only bits 56-63 matter (8 bits total)
# - Bits 56-59 and 60-63 must be set identically for symmetric display
# - Odd patterns (1, 3, 5, 7, 9, 11, 13, 15) produce visible output
# - Even patterns (0, 2, 4, 6, 8, 10, 12, 14) are blank
#
# For simple characters, use patterns:
# - Pattern 1: 2 red pixels (alternating)
# - Pattern 5: 4 red pixels (full)
# - Pattern 7: 4 alternating red/yellow pixels
# - Pattern 15: 4 yellow pixels (full)

SIMPLE_CHARS = {
    'I': [
        1,  # Row 0: 2 red pixels
        1,  # Row 1: 2 red pixels
        1,  # Row 2: 2 red pixels
        1,  # Row 3: 2 red pixels
        1,  # Row 4: 2 red pixels
        1,  # Row 5: 2 red pixels
        1,  # Row 6: 2 red pixels
        1,  # Row 7: 2 red pixels
    ],
    'L': [
        1,  # Row 0: 2 red pixels
        1,  # Row 1: 2 red pixels
        1,  # Row 2: 2 red pixels
        1,  # Row 3: 2 red pixels
        1,  # Row 4: 2 red pixels
        1,  # Row 5: 2 red pixels
        1,  # Row 6: 2 red pixels
        5,  # Row 7: 4 red pixels (bottom bar)
    ],
    'T': [
        5,  # Row 0: 4 red pixels (top bar)
        1,  # Row 1: 2 red pixels (center)
        1,  # Row 2: 2 red pixels
        1,  # Row 3: 2 red pixels
        1,  # Row 4: 2 red pixels
        1,  # Row 5: 2 red pixels
        1,  # Row 6: 2 red pixels
        1,  # Row 7: 2 red pixels
    ],
    'H': [
        1,  # Row 0: 2 red pixels (left)
        1,  # Row 1: 2 red pixels
        1,  # Row 2: 2 red pixels
        5,  # Row 3: 4 red pixels (middle bar)
        1,  # Row 4: 2 red pixels
        1,  # Row 5: 2 red pixels
        1,  # Row 6: 2 red pixels
        1,  # Row 7: 2 red pixels (right)
    ],
    'O': [
        5,  # Row 0: 4 red pixels (top)
        1,  # Row 1: 2 red pixels (sides)
        1,  # Row 2: 2 red pixels
        1,  # Row 3: 2 red pixels
        1,  # Row 4: 2 red pixels
        1,  # Row 5: 2 red pixels
        1,  # Row 6: 2 red pixels
        5,  # Row 7: 4 red pixels (bottom)
    ],
    'U': [
        1,  # Row 0: 2 red pixels (left)
        1,  # Row 1: 2 red pixels
        1,  # Row 2: 2 red pixels
        1,  # Row 3: 2 red pixels
        1,  # Row 4: 2 red pixels
        1,  # Row 5: 2 red pixels
        1,  # Row 6: 2 red pixels
        5,  # Row 7: 4 red pixels (bottom)
    ],
}

def display_simple_character(char='I', duration=5):
    """Display simple character using pattern-based encoding.
    
    Each row uses one of the 8 usable patterns (1, 3, 5, 7, 9, 11, 13, 15).
    Characters are built on Panel 1.
    
    Args:
        char: Character key from SIMPLE_CHARS
        duration: Display duration in seconds
    """
    hard_reset()
    
    char = char.upper()
    if char not in SIMPLE_CHARS:
        print(f"Character '{char}' not in SIMPLE_CHARS.")
        print(f"Available: {', '.join(SIMPLE_CHARS.keys())}")
        return
    
    patterns = SIMPLE_CHARS[char]
    
    print(f"\n{'='*70}")
    print(f"Simple Character: '{char}'")
    print(f"{'='*70}")
    print(f"Display duration: {duration} seconds\n")
    
    pattern_names = {
        1: "2 red pixels",
        3: "2 yellow pixels",
        5: "4 red pixels",
        7: "4 alternating red/yellow",
        9: "4 alternating red/green",
        11: "4 alternating yellow/green",
        13: "4 alternating red/yellow",
        15: "4 yellow pixels",
    }
    
    for row_idx, pattern_num in enumerate(patterns):
        desc = pattern_names.get(pattern_num, f"pattern {pattern_num}")
        print(f"Row {row_idx}: Pattern {pattern_num} ({desc})")
    
    print()
    
    start_time = time.time()
    
    while time.time() - start_time < duration:
        for row_idx, pattern_num in enumerate(patterns):
            # Create 64-bit pattern:
            # Bits 0-55: all zeros (unused)
            # Bits 56-59: pattern_num
            # Bits 60-63: pattern_num
            full_pattern = [0] * 56 + pattern_num_to_bits(pattern_num) + pattern_num_to_bits(pattern_num)
            
            send_clean(full_pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            set_row(row_idx)
            time.sleep(0.05)
            
            GPIO.output(OE, GPIO.LOW)
    
    print(f"Display complete!")


def pattern_num_to_bits(pattern_num):
    """Convert pattern number (0-15) to 4-bit list."""
    return [(pattern_num >> (3-i)) & 1 for i in range(4)]


def simple_character_interactive():
    """Interactive simple character display."""
    print(f"\nAvailable characters: {', '.join(SIMPLE_CHARS.keys())}")
    char = input("Enter a character (default 'I'): ").strip()
    if not char:
        char = 'I'
    char = char[0].upper()
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    display_simple_character(char, duration)


# FAST-REFRESH CHARACTER DISPLAY (Option 40)
# Uses persistence of vision: cycle rows FAST (10-20ms per row)
# so all rows appear lit simultaneously instead of scrolling

def display_simple_character_fast(char='I', duration=5, row_dwell_ms=10):
    """Display simple character with fast row cycling for persistence of vision.
    
    By cycling rows very quickly (10-20ms per row), all rows appear
    simultaneously lit due to human eye persistence of vision (~50-100ms).
    
    Args:
        char: Character key from SIMPLE_CHARS
        duration: Display duration in seconds
        row_dwell_ms: Time to display each row (milliseconds)
    """
    hard_reset()
    
    char = char.upper()
    if char not in SIMPLE_CHARS:
        print(f"Character '{char}' not in SIMPLE_CHARS.")
        print(f"Available: {', '.join(SIMPLE_CHARS.keys())}")
        return
    
    patterns = SIMPLE_CHARS[char]
    row_dwell_sec = row_dwell_ms / 1000.0
    
    print(f"\n{'='*70}")
    print(f"Fast-Refresh Character: '{char}'")
    print(f"{'='*70}")
    print(f"Display duration: {duration} seconds")
    print(f"Row dwell time: {row_dwell_ms}ms per row")
    print(f"Refresh rate: {1000/(row_dwell_ms*8):.1f} Hz (8 rows)\n")
    
    pattern_names = {
        1: "2 red pixels",
        3: "2 yellow pixels",
        5: "4 red pixels",
        7: "4 alternating red/yellow",
        9: "4 alternating red/green",
        11: "4 alternating yellow/green",
        13: "4 alternating red/yellow",
        15: "4 yellow pixels",
    }
    
    for row_idx, pattern_num in enumerate(patterns):
        desc = pattern_names.get(pattern_num, f"pattern {pattern_num}")
        print(f"Row {row_idx}: Pattern {pattern_num} ({desc})")
    
    print(f"\nCharacter should appear as a persistent shape (not scrolling)!\n")
    
    # CRITICAL: Turn ON output ONCE and keep it on during entire display
    GPIO.output(OE, GPIO.HIGH)
    
    start_time = time.time()
    cycle_count = 0
    
    try:
        while time.time() - start_time < duration:
            # Rapidly cycle through all rows WITHOUT turning output off
            for row_idx, pattern_num in enumerate(patterns):
                full_pattern = [0] * 56 + pattern_num_to_bits(pattern_num) + pattern_num_to_bits(pattern_num)
                
                send_clean(full_pattern)
                set_row(row_idx)
                
                time.sleep(row_dwell_sec)
            
            cycle_count += 1
    finally:
        GPIO.output(OE, GPIO.LOW)
    
    print(f"Display complete! ({cycle_count} complete cycles)")


def simple_character_fast_interactive():
    """Interactive fast-refresh character display."""
    print(f"\nAvailable characters: {', '.join(SIMPLE_CHARS.keys())}")
    char = input("Enter a character (default 'I'): ").strip()
    if not char:
        char = 'I'
    char = char[0].upper()
    
    duration_str = input("Display duration in seconds [10]: ").strip()
    duration = float(duration_str) if duration_str else 10.0
    
    dwell_str = input("Row dwell time in ms [15]: ").strip()
    row_dwell_ms = int(dwell_str) if dwell_str else 15
    
    display_simple_character_fast(char, duration, row_dwell_ms)


# ULTRA-FAST ROW CYCLING TEST (Option 41)
# Test if we can achieve fast enough refresh for persistence of vision
# Target: 50-60 Hz minimum (5-10ms per row for 8 rows)

def test_refresh_rate():
    """Test various refresh rates to find what works."""
    hard_reset()
    
    print(f"\n{'='*70}")
    print("REFRESH RATE TEST - Find minimum dwell time for readability")
    print(f"{'='*70}\n")
    
    # 'I' character: simple vertical bar
    char = 'I'
    patterns = SIMPLE_CHARS[char]
    
    test_dwell_times = [2, 3, 5, 10, 20]  # milliseconds
    
    for dwell_ms in test_dwell_times:
        dwell_sec = dwell_ms / 1000.0
        refresh_hz = 1000 / (dwell_ms * 8)
        
        print(f"\n{'='*50}")
        print(f"Testing {dwell_ms}ms per row ({refresh_hz:.1f} Hz refresh)")
        print(f"{'='*50}")
        print("Display starts in 2 seconds... watch for readability")
        time.sleep(2)
        
        GPIO.output(OE, GPIO.HIGH)
        
        start = time.time()
        while time.time() - start < 3:  # Show for 3 seconds
            for row_idx, pattern_num in enumerate(patterns):
                full_pattern = [0] * 56 + pattern_num_to_bits(pattern_num) + pattern_num_to_bits(pattern_num)
                send_clean(full_pattern)
                set_row(row_idx)
                time.sleep(dwell_sec)
        
        GPIO.output(OE, GPIO.LOW)
        
        response = input("\nIs the character readable? (yes/no): ").strip().lower()
        if response == 'yes':
            print(f"✓ {dwell_ms}ms works!")
        else:
            print(f"✗ {dwell_ms}ms too slow")
        
        time.sleep(1)
    
    print(f"\n{'='*70}")
    print("Test complete. Fastest readable dwell time is optimal.")
    print(f"{'='*70}")


def test_refresh_rate_interactive():
    """Run refresh rate test."""
    input("Press Enter to start refresh rate testing...")
    test_refresh_rate()


# ACCEPT HARDWARE LIMITATION, USE SCROLLING CREATIVELY (Option 42)
# The display has a fixed hardware row-scanning rate (~100ms/row)
# We can't speed it up, but we CAN use it for animations:
# - Animated patterns across rows
# - Text that "falls" down the display
# - Sequential frame animations

ANIMATED_SEQUENCES = {
    'bounce': [
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 0: pixel at start
        [0, 1, 0, 0, 0, 0, 0, 0],  # Row 1: pixel moves right
        [0, 0, 1, 0, 0, 0, 0, 0],  # Row 2: continues
        [0, 0, 0, 1, 0, 0, 0, 0],  # Row 3: 
        [0, 0, 0, 0, 1, 0, 0, 0],  # Row 4: reaches end
        [0, 0, 0, 1, 0, 0, 0, 0],  # Row 5: bounces back
        [0, 0, 1, 0, 0, 0, 0, 0],  # Row 6:
        [0, 1, 0, 0, 0, 0, 0, 0],  # Row 7: back to start
    ],
    'pulse': [
        [0, 0, 0, 1, 0, 0, 0, 0],  # Row 0: 1 pixel
        [0, 0, 1, 1, 1, 0, 0, 0],  # Row 1: 3 pixels
        [0, 1, 1, 1, 1, 1, 0, 0],  # Row 2: 5 pixels (pulse expands)
        [1, 1, 1, 1, 1, 1, 1, 1],  # Row 3: full
        [0, 1, 1, 1, 1, 1, 0, 0],  # Row 4: contracts
        [0, 0, 1, 1, 1, 0, 0, 0],  # Row 5:
        [0, 0, 0, 1, 0, 0, 0, 0],  # Row 6:
        [0, 0, 0, 0, 0, 0, 0, 0],  # Row 7: empty
    ],
    'wave': [
        [0, 0, 0, 1, 0, 0, 0, 0],  # Row 0: left
        [0, 0, 1, 1, 0, 0, 0, 0],  # Row 1
        [0, 1, 1, 0, 0, 0, 0, 0],  # Row 2
        [1, 1, 0, 0, 0, 0, 0, 0],  # Row 3: wave crest
        [1, 0, 0, 0, 0, 0, 0, 0],  # Row 4
        [0, 0, 0, 0, 0, 0, 0, 1],  # Row 5: right
        [0, 0, 0, 0, 0, 0, 1, 1],  # Row 6
        [0, 0, 0, 0, 0, 1, 1, 0],  # Row 7
    ],
}

def display_animated_sequence(sequence_name='bounce', duration=5, pattern_num=5):
    """Display an animated sequence using the hardware row-scanning.
    
    Since the display has a fixed hardware row-scan rate, we use it
    creatively to display animations: a different bitmap pattern on
    each row creates the illusion of motion/animation as rows scroll.
    
    Args:
        sequence_name: Key from ANIMATED_SEQUENCES
        duration: Display duration in seconds
        pattern_num: 4-bit pattern to use (1-15, should be odd for visibility)
    """
    hard_reset()
    
    if sequence_name not in ANIMATED_SEQUENCES:
        print(f"Sequence '{sequence_name}' not found.")
        print(f"Available: {', '.join(ANIMATED_SEQUENCES.keys())}")
        return
    
    sequence = ANIMATED_SEQUENCES[sequence_name]
    
    print(f"\n{'='*70}")
    print(f"Animated Sequence: '{sequence_name}'")
    print(f"{'='*70}")
    print(f"Display duration: {duration} seconds")
    print(f"Pattern: {pattern_num} (using bit pattern {pattern_num_to_bits(pattern_num)})\n")
    
    # Map bitmap to pattern bits
    # Each row has 8 binary values; we need to convert to 4-bit pattern
    # Since pattern controls all pixels, we use the pattern directly
    # and the bitmap just shows conceptually where pixels would go
    
    print("Animation sequence:")
    for row_idx, bitmap in enumerate(sequence):
        bitmap_str = ''.join(['█' if bit else '░' for bit in bitmap])
        print(f"  Row {row_idx}: {bitmap_str}")
    
    print()
    
    GPIO.output(OE, GPIO.HIGH)
    
    start_time = time.time()
    cycle_count = 0
    
    try:
        while time.time() - start_time < duration:
            # Cycle through sequence rows
            for row_idx, bitmap in enumerate(sequence):
                # Use the specified pattern for all visible rows
                # (bitmap just shows which pixels light in this implementation)
                full_pattern = [0] * 56 + pattern_num_to_bits(pattern_num) + pattern_num_to_bits(pattern_num)
                
                send_clean(full_pattern)
                set_row(row_idx)
                
                # Let hardware handle the timing
                time.sleep(0.1)
            
            cycle_count += 1
    finally:
        GPIO.output(OE, GPIO.LOW)
    
    print(f"Animation complete! ({cycle_count} complete sequences)")


def animated_sequence_interactive():
    """Interactive animated sequence display."""
    print(f"\nAvailable sequences: {', '.join(ANIMATED_SEQUENCES.keys())}")
    seq = input("Enter sequence name (default 'bounce'): ").strip()
    if not seq:
        seq = 'bounce'
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    pattern_str = input("Pattern number 1-15 [5]: ").strip()
    pattern_num = int(pattern_str) if pattern_str else 5
    if pattern_num % 2 == 0:
        print("Warning: even patterns are blank. Using nearest odd pattern...")
        pattern_num = pattern_num + 1 if pattern_num < 8 else pattern_num - 1
    
    display_animated_sequence(seq, duration, pattern_num)


def test_working_pattern_details():
    print("- Which columns have pixels lit? (0-7)")
    print("- What colors? (red, green, blue, magenta, cyan, yellow, white, etc.)")
    print("- Any columns completely dark?\n")
    
    working_patterns_detail = [
        ("Pattern 1: [0,1,0,1]*16 (baseline)", [0,1,0,1]*16),
        ("Pattern 2: [0,0,1,0]*16 (green only)", [0,0,1,0]*16),
        ("Pattern 3: [1,0,0,1]*16 (cols 0+3)", [1,0,0,1]*16),
        ("Pattern 4: [0,1,0,1]*16 (cols 1+3)", [0,1,0,1]*16),
        ("Pattern 5: [0]*8+[1]*8 (right half)", [0]*8+[1]*8),
        ("Pattern 6: [1,0,0]*21+[1] (triple)", [1,0,0]*21+[1]),
    ]
    
    details = []
    
    for name, pattern in working_patterns_detail:
        try:
            print(f"\n{name}")
            print(f"Pattern bytes: {pattern}")
            
            send_clean(pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            # Display for 3 seconds
            start = time.time()
            while time.time() - start < 3:
                set_row(0)
                time.sleep(0.01)
            
            GPIO.output(OE, GPIO.LOW)
            
            # Ask for detailed description
            description = input("Describe what you see (which columns lit, colors, dark columns): ").strip()
            details.append((name, pattern, description))
            
            time.sleep(1)
            
        except Exception as e:
            print(f"Error: {e}")
            GPIO.output(OE, GPIO.LOW)
    
    # Summary
    print(f"\n{'='*70}")
    print("PATTERN ANALYSIS SUMMARY:")
    print(f"{'='*70}\n")
    for name, pattern, description in details:
        print(f"{name}")
        print(f"  Result: {description}\n")
    
    print("This information will help us understand:")
    print("- Bit-to-pixel mapping")
    print("- Color encoding")
    print("- Which columns correspond to which bits")
    print("- Whether we can make readable characters with different patterns per row")


def test_all_16_bit_combinations():
    """Test all 16 possible 4-bit patterns to map complete encoding."""
    hard_reset()
    
    print(f"\n{'='*70}")
    print("EXHAUSTIVE BIT PATTERN TEST: All 16 Four-Bit Combinations")
    print(f"{'='*70}\n")
    print("Testing all 16 possible 4-bit patterns (0000 through 1111).")
    print("Each pattern repeated 16 times to fill 64-bit shift register.")
    print("For each, describe: columns lit, colors, blank areas\n")
    
    # All 16 four-bit combinations
    bit_combinations = [
        [0,0,0,0],  # 0000
        [1,0,0,0],  # 1000
        [0,1,0,0],  # 0100
        [1,1,0,0],  # 1100
        [0,0,1,0],  # 0010
        [1,0,1,0],  # 1010
        [0,1,1,0],  # 0110
        [1,1,1,0],  # 1110
        [0,0,0,1],  # 0001
        [1,0,0,1],  # 1001
        [0,1,0,1],  # 0101
        [1,1,0,1],  # 1101
        [0,0,1,1],  # 0011
        [1,0,1,1],  # 1011
        [0,1,1,1],  # 0111
        [1,1,1,1],  # 1111
    ]
    
    results = []
    
    for idx, bits in enumerate(bit_combinations):
        pattern = bits * 16  # Repeat 16 times
        bit_string = ''.join(map(str, bits))
        
        try:
            print(f"[{idx:2d}/16] Pattern {bit_string} (decimal {int(bit_string, 2)})")
            print(f"       Binary: {bits} repeated 16 times")
            
            send_clean(pattern)
            GPIO.output(OE, GPIO.HIGH)
            
            # Display for 2 seconds
            start = time.time()
            while time.time() - start < 2:
                set_row(0)
                time.sleep(0.01)
            
            GPIO.output(OE, GPIO.LOW)
            
            # Ask user what they see
            response = input("       What do you see? (description or 'skip'): ").strip()
            
            if response.lower() != 'skip':
                results.append((idx, bit_string, bits, response))
                print(f"       Recorded: {response[:60]}...")
            else:
                print(f"       Skipped.")
            
            print()
            time.sleep(0.5)
            
        except Exception as e:
            print(f"       Error: {e}\n")
            GPIO.output(OE, GPIO.LOW)
    
    # Summary
    print(f"\n{'='*70}")
    print("EXHAUSTIVE TEST RESULTS:")
    print(f"{'='*70}\n")
    print(f"{'Idx':<4} {'Pattern':<8} {'Decimal':<8} {'Response':<50}")
    print("-" * 75)
    for idx, bit_string, bits, response in results:
        decimal = int(bit_string, 2)
        print(f"{idx:<4} {bit_string:<8} {decimal:<8} {response[:48]:<50}")
    
    print(f"\nTotal patterns tested: {len(results)}/16")
    print("\nThis complete map shows:")
    print("  - Which bit patterns produce output vs. blanks")
    print("  - What colors each pattern generates")
    print("  - Bit-to-pixel and bit-to-color relationships")
    print("\nUse this to design row-based characters with specific patterns per row.")


def test_all_16_bit_interactive():
    """Run exhaustive bit pattern test."""
    confirm = input("Run exhaustive 16-pattern test? This will take ~40 seconds. (y/n): ").strip().lower()
    if confirm == 'y':
        test_all_16_bit_combinations()
    else:
        print("Test cancelled.")


def test_working_patterns_interactive():
    """Run detailed pattern analysis."""
    confirm = input("Run detailed pattern analysis? (y/n): ").strip().lower()
    if confirm == 'y':
        test_working_pattern_details()
    else:
        print("Analysis cancelled.")


def test_single_pixel_interactive():
    """Interactive single pixel test."""
    confirm = input("Run single pixel pattern tests? (This will display various patterns. y/n): ").strip().lower()
    if confirm == 'y':
        test_single_pixel_patterns()
    else:
        print("Test cancelled.")


def display_row_animation(animation_type='scanner', duration=5):
    """Display simple row-based animations using row selection.
    
    Args:
        animation_type: Type of animation ('scanner', 'pulse', 'blink', 'solid_bar')
        duration: Display duration in seconds
    """
    hard_reset()
    
    print(f"\n{'='*70}")
    print(f"Row Animation: {animation_type.upper()}")
    print(f"{'='*70}\n")
    
    # Send the [0,1,0,1] pattern
    pattern = [0, 1, 0, 1] * 16
    send_clean(pattern)
    
    # Enable output
    GPIO.output(OE, GPIO.HIGH)
    print(f"Displaying animation '{animation_type}' for {duration} seconds...")
    
    start_time = time.time()
    
    if animation_type == 'scanner':
        # Bouncing bar that moves up and down
        rows = list(range(8))
        while time.time() - start_time < duration:
            # Move down (0 to 7)
            for row in rows:
                set_row(row)
                time.sleep(0.05)
            # Move up (7 to 0)
            for row in reversed(rows):
                set_row(row)
                time.sleep(0.05)
    
    elif animation_type == 'pulse':
        # Slower smooth bar cycling (like solid_bar but slower)
        rows = list(range(8))
        while time.time() - start_time < duration:
            for row in rows:
                set_row(row)
                time.sleep(0.15)  # Slower than solid_bar (0.1)
                if time.time() - start_time >= duration:
                    break
    
    elif animation_type == 'blink':
        # Alternating top/bottom halves
        top_rows = [0, 1, 2, 3]
        bottom_rows = [4, 5, 6, 7]
        while time.time() - start_time < duration:
            # Show top
            for _ in range(4):  # Show top for 4 cycles
                for row in top_rows:
                    set_row(row)
                    time.sleep(0.04)
            # Show bottom
            for _ in range(4):  # Show bottom for 4 cycles
                for row in bottom_rows:
                    set_row(row)
                    time.sleep(0.04)
    
    elif animation_type == 'solid_bar':
        # Single bar bouncing up and down (like scanner but with 0.1s timing)
        rows = list(range(8))
        while time.time() - start_time < duration:
            # Move down (0 to 7)
            for row in rows:
                set_row(row)
                time.sleep(0.1)
            # Move up (7 to 0)
            for row in reversed(rows):
                set_row(row)
                time.sleep(0.1)
    
    else:
        print(f"Unknown animation type: {animation_type}")
    
    GPIO.output(OE, GPIO.LOW)
    print(f"Animation complete!")


def row_animation_interactive():
    """Interactive row animation display."""
    animations = ['scanner', 'pulse', 'blink', 'solid_bar']
    print(f"\nAvailable animations: {', '.join(animations)}")
    anim = input("Enter animation type (default 'scanner'): ").strip().lower()
    if not anim or anim not in animations:
        anim = 'scanner'
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    display_row_animation(anim, duration)


def display_static_character(char, duration=5, bit_to_use=1):
    """Display a single character statically on all rows.
    
    Args:
        char: Single character to display ('H', 'I', 'O', 'TEST', 'ALT')
        duration: How long to display in seconds
        bit_to_use: Unused (kept for API compatibility)
    """
    test_rows = list(range(7))  # Rows 0-6
    
    # Hard reset first to ensure clean state
    hard_reset()
    
    char = char.upper()
    if char not in SIMPLE_CHARS:
        print(f"Character '{char}' not supported.")
        print(f"Available characters: {', '.join(sorted(SIMPLE_CHARS.keys()))}")
        print(f"Note: All characters currently display the same working pattern.")
        print(f"This is a temporary limitation while we debug character-specific patterns.")
        return
    
    pattern = list(SIMPLE_CHARS[char])  # Convert tuple to list
    
    print(f"\n{'='*70}")
    print(f"DISPLAYING CHARACTER: '{char}'")
    print(f"{'='*70}")
    print(f"Character will display for {duration} seconds on all rows...")
    print(f"Pattern length: {len(pattern)} bits")
    print(f"Pattern type: {type(SIMPLE_CHARS[char])}")
    print(f"{'='*70}\n")
    
    # Raw pattern debug
    print(f"Raw pattern:\n{pattern}\n")
    
    print(f"Pattern ({len(pattern)} bits):")
    for i in range(0, min(len(pattern), 64), 4):
        col_num = i // 4
        col_pattern = pattern[i:i+4]
        is_on = "ON" if col_pattern == [0, 1, 0, 1] else f"{''.join(map(str, col_pattern))}"
        print(f"  Bits {i:2d}-{i+3:2d}: {col_pattern} → Column {col_num}: {is_on}")
    
    ones_count = sum(pattern)
    print(f"\nTotal 1s in pattern: {ones_count}/{len(pattern)}")
    
    if ones_count == 0:
        print("⚠ WARNING: Pattern is all zeros! Nothing will display!")
        return
    
    # Diagnostic: Compare with known working pattern
    working_pattern = [0, 1, 0, 1] * 16
    print(f"\nDIAGNOSTIC:")
    print(f"  Working pattern (first 20): {working_pattern[:20]}")
    print(f"  Current pattern (first 20): {pattern[:20]}")
    print(f"  Patterns identical? {pattern == working_pattern}")
    
    # Send pattern using send_clean (which flushes the chain with 160 leading zeros)
    print(f"\nSending {len(pattern)} bits to shift register (with 160 leading zeros)...")
    full_send = [0] * 160 + list(pattern)
    print(f"Total bits being sent: {len(full_send)}")
    send_clean(pattern)
    
    print("Pattern loaded. Display ON...")
    
    # Display for the specified duration with multiplexing
    GPIO.output(OE, GPIO.HIGH)
    start_time = time.time()
    
    while time.time() - start_time < duration:
        for row in test_rows:
            set_row(row)
            time.sleep(0.010)  # 10ms per row (increased for brightness)
    
    GPIO.output(OE, GPIO.LOW)
    
    print(f"Display OFF. Test complete!")


def static_character_interactive():
    """Interactive static character display."""
    char = input("Enter a single character to display (A-Z, default 'H'): ").strip()
    if not char:
        char = 'H'
    char = char[0]  # Take only first character
    
    duration_str = input("Display duration in seconds [5]: ").strip()
    duration = float(duration_str) if duration_str else 5.0
    
    bit_choice = input("Which bit to use? 0=YELLOW, 1=RED, 2=GREEN, 3=BLUE [1]: ").strip()
    bit_to_use = int(bit_choice) if bit_choice and bit_choice in '0123' else 1
    
    display_static_character(char, duration, bit_to_use)


def text_display_interactive():
    """Interactive text display - user enters text to scroll."""
    text = input("Enter text to scroll (uppercase letters, max 20 chars): ").strip()[:20]
    if not text:
        text = "HI"
    
    scroll_speed = float(input("Scroll speed in ms per frame [80]: ") or 80) / 1000.0
    
    scroll_text(text, scroll_speed, bit_to_use=1)


# PANEL SHIFT ANIMATION (Option 43)
# Uses the same clean multiplexing approach as Option 25
# but creates continuous scrolling animation

def panel_shift_animation(duration=10, num_repeats=3):
    """Create panel-shift animation effect using clean multiplexing.
    
    Uses the same proven approach as Option 25 (production_text_display):
    - Send pattern ONCE to shift registers
    - Multiplex through rows 0-6 ONLY (excludes row 7)
    - Keep OE HIGH during multiplexing
    - Creates smooth left-to-right scrolling animation
    
    Args:
        duration: Total display duration in seconds
        num_repeats: Number of complete animation cycles
    """
    hard_reset()
    
    print(f"\n{'='*70}")
    print("PANEL SHIFT ANIMATION - Clean Scrolling Display")
    print(f"{'='*70}")
    print("Using same multiplexing as Option 25 (excludes row 7 interference)")
    print("Creating smooth left-to-right colored panel animation...\n")
    
    test_rows = list(range(7))  # Rows 0-6 ONLY (not row 7!)
    
    # Pattern for color-changing animation across panels
    # First half: all 8 panels YELLOW (panels 1-8)
    # Second half: panels 1-4 stay YELLOW, panels 5-8 turn RED
    # 
    # Encoding:
    # - Yellow = [1,0,0,0] (Bit 0 only)
    # - Red = [0,1,1,1] (Bits 1+2+3)
    # - Each panel is 1 column = 4 bits
    #
    # Pattern structure (64 bits = 16 columns, but we use 8 panels = 32 bits):
    # First 32 bits: 8 columns of YELLOW (panels 1-8 all yellow)
    # Second 32 bits: 4 columns of YELLOW (panels 1-4) + 4 columns of RED (panels 5-8)
    pattern = [1,0,0,0] * 8 + [1,0,0,0] * 4 + [0,1,1,1] * 4  # 32 bits (8 columns) = complete display
    
    total_start = time.time()
    state_duration = 1.0  # Show each state for 1 second
    
    try:
        for rep in range(num_repeats):
            if time.time() - total_start >= duration:
                break
            
            print(f"Animation cycle {rep+1}/{num_repeats}...")
            
            # State 1: All 8 panels YELLOW (first 32 bits)
            state1 = [1,0,0,0] * 8  # 32 bits all yellow
            # Pad to 64 bits to match shift register size
            display1 = state1 + [0] * 32
            
            print("  State 1: All panels YELLOW")
            GPIO.output(STB, GPIO.LOW)
            for b in display1:
                GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
                GPIO.output(CLK, GPIO.HIGH)
                time.sleep(0.0001)
                GPIO.output(CLK, GPIO.LOW)
                time.sleep(0.0001)
            GPIO.output(STB, GPIO.HIGH)
            GPIO.output(OE, GPIO.HIGH)
            
            # Display state 1 for duration with row multiplexing
            frame_start = time.time()
            while time.time() - frame_start < state_duration:
                for row in test_rows:
                    set_row(row)
                    time.sleep(0.003)
            
            GPIO.output(OE, GPIO.LOW)
            
            if time.time() - total_start >= duration:
                break
            
            # State 2: Panels 1-4 YELLOW, Panels 5-8 RED
            state2 = [1,0,0,0] * 4 + [0,1,1,1] * 4  # 32 bits: yellow then red
            # Pad to 64 bits to match shift register size
            display2 = state2 + [0] * 32
            
            print("  State 2: Panels 1-4 YELLOW, Panels 5-8 RED")
            GPIO.output(STB, GPIO.LOW)
            for b in display2:
                GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
                GPIO.output(CLK, GPIO.HIGH)
                time.sleep(0.0001)
                GPIO.output(CLK, GPIO.LOW)
                time.sleep(0.0001)
            GPIO.output(STB, GPIO.HIGH)
            GPIO.output(OE, GPIO.HIGH)
            
            # Display state 2 for duration with row multiplexing
            frame_start = time.time()
            while time.time() - frame_start < state_duration:
                for row in test_rows:
                    set_row(row)
                    time.sleep(0.003)
            
            GPIO.output(OE, GPIO.LOW)
    finally:
        GPIO.output(OE, GPIO.LOW)
    
    print(f"\n{'='*70}")
    print("Animation complete!")
    print("Clean scrolling display with no row 7 interference")
    print(f"{'='*70}")


def panel_shift_animation_interactive():
    """Interactive panel shift animation."""
    duration_str = input("Display duration in seconds [10]: ").strip()
    duration = float(duration_str) if duration_str else 10.0
    
    repeats_str = input("Number of animation cycles [3]: ").strip()
    num_repeats = int(repeats_str) if repeats_str else 3
    
    panel_shift_animation(duration, num_repeats)


MENU = {"1": ("bit walk", bitwalk), "2": ("chain length", chain), "3": ("row scan", rowscan), "4": ("clear", clear), "5": ("pulse A0/A1 as row clock", pulse), "6": ("steady A0/A1 for multimeter", meter_check), "7": ("scan all 16 combos of J2 1/3/5/6", scan16), "8": ("fill: L ones after a clean flush", fill), "9": ("DATA level vs clocked contents", levelprobe), "10": ("reassign CLK/DATA/STB/OE roles", roles), "11": ("try all 24 CLK/DATA/STB/OE assignments", permscan), "12": ("hold each control pin LOW/HIGH, note effect", pinprobe), "13": ("static pin states with baseline for meter work", pinstate), "14": ("inverted CLK test (J2-8 CLK, J2-4 DATA, J2-9 LATCH, J2-10 enable)", invtest), "15": ("what gates SIN: row pins vs J2-4", sinprobe), "15b": ("diagnostic: does CLK/STB/OE affect SIN?", sincheck), "16": ("slow CLK pulses with meter on SIN/SOUT (at multiple rows)", slowclk), "17": ("map chain architecture: patterns → columns → colors", mapchain), "18": ("color decoder: test bit combinations → colors", color_decoder), "19": ("pattern verifier: verify encoding rules with known patterns", pattern_verifier), "20": ("production test: real data patterns with verified encoding", production_test), "21": ("row consistency check: test key patterns on all rows", row_consistency_check), "22": ("row 7 character test: draw/scroll letters on row 7", row7_character_test), "23": ("production row color decoder: 15-bit test on Row 0", production_row_color_decoder), "24": ("production scroll test: validate rows 2-6 with scrolling", production_scroll_test), "25": ("production text display: scroll text on rows 2-6", production_text_display), "26": ("text display: scroll custom text (interactive)", text_display_interactive), "26b": ("DEBUG: test known working pattern", test_known_working_pattern), "26c": ("DEBUG: H pattern vs working pattern", test_h_pattern_vs_working), "26d": ("DEBUG: row 7 isolation test", test_row7_isolation), "27": ("static character: display single letter permanently", static_character_interactive), "28": ("row-based character: use row selection to display letters", row_based_character_interactive), "29": ("row animations: scanner, pulse, blink, solid_bar", row_animation_interactive), "30": ("single pixel test: try various sparse patterns", test_single_pixel_interactive), "31": ("pattern details: analyze 6 working patterns in detail", test_working_patterns_interactive), "32": ("exhaustive 16-bit test: map all 4-bit combinations", test_all_16_bit_interactive), "33": ("pattern-based character: per-row custom patterns", pattern_based_character_interactive), "34": ("bitmap character: 8-pixel per-row bitmaps (TRUE character shapes)", bitmap_character_interactive), "35": ("pixel mapping: discover bit-to-pixel layout (DIAGNOSTIC)", pixel_mapping_interactive), "35b": ("simple pixel mapping: test 4 bits individually (SIMPLER)", simple_pixel_mapping_interactive), "36": ("CORRECTED bitmap character: using Bit 3 as ENABLE", corrected_bitmap_character_interactive), "37": ("panel mapping: discover bit-to-panel layout", panel_mapping_interactive), "38": ("active bits pattern mapping: test 16 patterns on bits 56-63", pattern_to_bit_mapping_interactive), "39": ("simple character display: readable I/L/T/H/O/U", simple_character_interactive), "40": ("FAST-REFRESH character: persistence of vision (~15ms per row)", simple_character_fast_interactive), "41": ("refresh rate test: find minimum dwell time (2/3/5/10/20ms)", test_refresh_rate_interactive), "42": ("animated sequences: use hardware row-scan for creative animations", animated_sequence_interactive), "43": ("panel shift animation: colored panels scrolling left-to-right", panel_shift_animation_interactive)}

try:
    while True:
        for k, (name, _) in MENU.items():
            print(f"{k}) {name}")
        c = input("Choice (q to quit): ").strip()
        if c == "q":
            break
        if c in MENU:
            # Hard reset before running any test
            hard_reset()
            MENU[c][1]()
except KeyboardInterrupt:
    pass
finally:
    GPIO.output(OE, GPIO.LOW)
    for p in [CLK, DATA, STB] + ROW_PINS:
        GPIO.output(p, GPIO.HIGH)
    GPIO.cleanup()
