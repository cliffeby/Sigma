import time
import threading
from gpiozero import DigitalOutputDevice

# ==========================================
# 1. PIN DEFINITIONS (BCM Numbering)
# ==========================================
PIN_OE  = 17  # Master Enable (HIGH = ON, LOW = OFF/Blank)
PIN_STB = 27  # Latch (Latches on LOW -> HIGH rising edge)
PIN_SIN = 22  # Serial Data
PIN_CLK = 23  # Serial Clock

PIN_A0  = 5   # Row Address 1's place
PIN_A1  = 6   # Row Address 2's place
PIN_A2  = 13  # Row Address 4's place

# Color constants
OFF    = 0
RED    = 1
GREEN  = 2
YELLOW = 3  # Red + Green simultaneously

# ==========================================
# 2. STANDARD 5x7 ASCII FONT BITMAPS
# Each character is 7 rows of 5-bit integers (MSB = leftmost column)
# ==========================================
FONT_5X7 = {
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    '$': [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    '.': [0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C],
    ',': [0x00, 0x00, 0x00, 0x00, 0x04, 0x04, 0x08],
    '-': [0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00],
    '!': [0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04],
    '0': [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    '1': [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    '2': [0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F],
    '3': [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    '4': [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    '5': [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    '6': [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    '7': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    '8': [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    '9': [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    'A': [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'B': [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    'C': [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    'D': [0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C],
    'E': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    'F': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    'G': [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    'H': [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'I': [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    'J': [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    'K': [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    'L': [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    'M': [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    'N': [0x11, 0x11, 0x19, 0x15, 0x13, 0x11, 0x11],
    'O': [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'P': [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    'Q': [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    'R': [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    'S': [0x0E, 0x11, 0x10, 0x0E, 0x01, 0x11, 0x0E],
    'T': [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    'U': [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'V': [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    'W': [0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A],
    'X': [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    'Y': [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    'Z': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
}

# ==========================================
# 3. DISPLAY CONTROLLER CLASS
# ==========================================
class CDSProviewDisplay:
    def __init__(self, swap_rg=False, reverse_modules=True):
        # Initialize GPIO pins safely (OE starts LOW so display is blanked)
        self.oe  = DigitalOutputDevice(PIN_OE, initial_value=False)
        self.stb = DigitalOutputDevice(PIN_STB, initial_value=False)
        self.sin = DigitalOutputDevice(PIN_SIN, initial_value=False)
        self.clk = DigitalOutputDevice(PIN_CLK, initial_value=False)

        self.a0  = DigitalOutputDevice(PIN_A0, initial_value=False)
        self.a1  = DigitalOutputDevice(PIN_A1, initial_value=False)
        self.a2  = DigitalOutputDevice(PIN_A2, initial_value=False)

        # Orientation flags (adjust if Red/Green or left/right modules are inverted)
        self.swap_rg = swap_rg
        self.reverse_modules = reverse_modules

        # Framebuffer: 7 rows x 8 characters, each entry is a list of 80 bits
        self.row_buffers = [[0] * 80 for _ in range(7)]
        self._lock = threading.Lock()
        self._running = False
        self._thread = None

    def set_text(self, text, colors=None):
        """
        Updates the 8-character display buffer.
        :param text: String up to 8 characters (padded/truncated automatically).
        :param colors: Single color int (RED/GREEN/YELLOW) OR list of 8 color ints.
        """
        text = text.upper().ljust(8)[:8]
        if colors is None:
            char_colors = [RED] * 8
        elif isinstance(colors, int):
            char_colors = [colors] * 8
        else:
            char_colors = (list(colors) + [RED] * 8)[:8]

        new_buffers = []
        for row_idx in range(7):
            row_bits = []
            # Iterate through modules in shift-register order
            module_indices = range(7, -1, -1) if self.reverse_modules else range(8)

            for mod_i in module_indices:
                ch = text[mod_i]
                col = char_colors[mod_i]
                glyph_row = FONT_5X7.get(ch, FONT_5X7[' '])[row_idx]

                red_on   = 1 if (col & RED) else 0
                green_on = 1 if (col & GREEN) else 0

                # Build 5 column bits for Red and 5 column bits for Green
                r_bits = [(1 if (glyph_row & (1 << (4 - c))) else 0) & red_on for c in range(5)]
                g_bits = [(1 if (glyph_row & (1 << (4 - c))) else 0) & green_on for c in range(5)]

                # Combine into 10 bits per character module
                if self.swap_rg:
                    row_bits.extend(g_bits + r_bits)
                else:
                    row_bits.extend(r_bits + g_bits)

            new_buffers.append(row_bits)

        with self._lock:
            self.row_buffers = new_buffers

    def _shift_out_row(self, bits):
        """Clocks 80 bits into the TB62705CF shift registers."""
        for bit in bits:
            self.sin.value = bool(bit)
            self.clk.on()
            self.clk.off()

    def _set_row_address(self, row):
        """Sets A0, A1, A2 for rows 0..6."""
        self.a0.value = bool(row & 0x01)
        self.a1.value = bool(row & 0x02)
        self.a2.value = bool(row & 0x04)

    def _refresh_loop(self):
        """Background multiplexing loop scanning rows 0 through 6."""
        while self._running:
            with self._lock:
                buffers = self.row_buffers

            for row in range(7):
                if not self._running:
                    break

                # 1. Blank output to prevent ghosting during address/data change
                self.oe.off()

                # 2. Shift 80 column bits for the upcoming row
                self._shift_out_row(buffers[row])

                # 3. Set row multiplexer address (A0..A2)
                self._set_row_address(row)

                # 4. Latch data on LOW -> HIGH transition
                self.stb.on()
                self.stb.off()

                # 5. Enable display for this row's dwell time (~1.5 ms -> ~95 Hz refresh)
                self.oe.on()
                time.sleep(0.0015)

        # Ensure display is blanked when loop exits
        self.oe.off()

    def start(self):
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._refresh_loop, daemon=True)
            self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join()
        self.oe.off()

# ==========================================
# 4. DEMO / PROGRESSIVE JACKPOT TEST
# ==========================================
if __name__ == "__main__":
    display = CDSProviewDisplay(swap_rg=False, reverse_modules=True)
    display.start()

    try:
        print("Running progressive jackpot demo (Ctrl+C to exit)...")
        # Test multicolor banner
        display.set_text("777 WIN!", [RED, RED, RED, OFF, GREEN, YELLOW, YELLOW, GREEN])
        time.sleep(3)

        # Simulate incrementing progressive meter
        jackpot = 1000.00
        while True:
            formatted = f"${jackpot:7.2f}"  # e.g., "$1000.00"
            display.set_text(formatted, GREEN)
            jackpot += 0.05
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nBlanking display and exiting...")
    finally:
        display.stop()
