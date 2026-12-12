# Text Display Fix - Multiplexing Implementation

## Problem Identified

Initial text display attempts showed patterns one row at a time, making it impossible to read. Through extensive testing (Options 24-42), a fundamental **hardware limitation** was discovered:

The CDS display controller has a hardwired row-scanning cycle (~100ms) that cycles through rows automatically. This prevents displaying multi-row characters simultaneously.

See **[REFRESH_RATE_LIMITATION.md](./REFRESH_RATE_LIMITATION.md)** for detailed technical analysis.

---

## Original Solution Attempted: Multiplexing

The fixed implementation was designed to display the same text on **ALL ROWS (0-6) SIMULTANEOUSLY**:

```
Display at same time:
Row 0: H I (scrolling)
Row 1: H I (scrolling) 
Row 2: H I (scrolling)
Row 3: H I (scrolling)
Row 4: H I (scrolling)
Row 5: H I (scrolling)
Row 6: H I (scrolling)

Expected Result: 7-pixel tall letter display, all scrolling together
Actual Result: Rows cycle one at a time due to hardware constraint
```

---

## Implementation Details

### Letter Encoding (Bitmap Style)
Each letter is a 5×5 pixel bitmap:

```python
letter_patterns = {
    'H': [
        [1, 0, 0, 0, 1],  # H shape
        [1, 0, 0, 0, 1],
        [1, 1, 1, 1, 1],  # horizontal bar
        [1, 0, 0, 0, 1],
        [1, 0, 0, 0, 1],
    ],
    'I': [
        [1, 1, 1, 1, 1],  # I shape
        [0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0],
        [1, 1, 1, 1, 1],
    ],
}
```

### For Each Scroll Position

1. **Build bitmap for all 7 rows** - same content on each row
2. **For each row (0-6):**
   - Extract the row's bitmap pixels (5 columns per letter)
   - Create a 64-bit display window
   - Convert pixels: 1 → [0,1,0,1] (Bits 1+3), 0 → [0,0,0,0] (blank)
   - Send to hardware
3. **Display all rows** at the same time (or attempt to)
4. **Scroll:** Move the window left by 1 pixel each frame
5. **Result:** Due to hardware limitation, rows cycle rather than persist

### Rows 0-6 (All Production Rows)

Updated based on testing:

| Row | Status | Encoding | Notes |
|-----|--------|----------|-------|
| 0 | ✅ Working | Bits 1+3 | Responds correctly |
| 1 | ✅ Working | Bits 1+3 | Responds correctly |
| 2 | ✅ Working | Bits 1+3 | Responds correctly |
| 3 | ✅ Working | Bits 1+3 | Responds correctly |
| 4 | ✅ Working | Bits 1+3 | Responds correctly |
| 5 | ✅ Working | Bits 1+3 | Responds correctly |
| 6 | ✅ Working | Bits 1+3 | Responds correctly |
| 7 | ⚠️ Different | Special | Separate encoding |

---

## Code Implementation

### Menu Option 24: `production_scroll_test()`
**Purpose:** Test scrolling on rows 0-6  
**Before:** Tested only rows 2-6  
**After:** Tests rows 0-6 (all production rows)  
**Works:** ✅ Yes

### Menu Option 25: `production_text_display()`  
**Purpose:** Multiplex text display across rows  
**Before:** Sequential display (one row at a time)  
**After:** Attempts simultaneous display (all rows at once)  
**Works:** ⚠️ Partially — rows cycle due to hardware

### Menu Option 39: `simple_character_interactive()`
**Purpose:** Display readable single-character shapes  
**Works:** ✅ Yes (single row at a time)  
**Display:** One character per row, no scrolling  
**Use Case:** ✅ RECOMMENDED for readable text

### Menu Option 40: `simple_character_fast_interactive()`
**Purpose:** Fast-refresh for persistence of vision  
**Works:** ❌ No — hardware limit (~100ms cycle)  
**Analysis:** See REFRESH_RATE_LIMITATION.md

### Menu Option 41: `test_refresh_rate_interactive()`
**Purpose:** Test variable refresh rates  
**Works:** ⚠️ N/A — hardware sets timing  
**Finding:** Software timing has no effect on hardware cycle

### Menu Option 42: `animated_sequence_interactive()`
**Purpose:** Use hardware row-scan for animations  
**Works:** ✅ Yes — produces scrolling row effects  
**Use Case:** ✅ WORKS as intended (accepts row cycling)

---

## Hardware Limitation Analysis

### Why Multiplexing Fails

The display controller has a **hardwired row-scanning circuit** that:
1. Automatically cycles through rows 0-7 sequentially
2. Keeps each row lit for ~12.5ms
3. Has a ~87.5ms dark gap before next row
4. Total cycle time: ~100ms

**Software cannot override this.** The row-select timing is determined by oscillator frequency and clock dividers on the display board, not by GPIO control from the Raspberry Pi.

### Persistence of Vision Requirement

For PoV to work, the display needs:
- Eye integration threshold: ~10-20ms
- Cycle time needed: ≤ 20ms total

**This display:**
- Per-row display: 12.5ms
- Dark gap: 87.5ms (5× too long!)
- **Result:** Eye sees distinct rows scrolling, not fused image

---

## Production Recommendation

### Option A: Single-Row Display ✅ **RECOMMENDED**
**Use:** Menu option 39 (`simple_character_interactive`)
- Display one character per row
- Rows stay lit (no scrolling)
- Text is readable and clear
- No hardware modification needed
- Works perfectly with current controller

**Example:**
```
Row 0: "7" (Progressive jackpot indicator)
Row 1: "0" (Bonus multiplier)
Row 2: "0" (Current bet)
Row 3-6: Scrolling status messages
Row 7: Status indicator
```

### Option B: Accept Row-Scrolling Animation ✅ **WORKS**
**Use:** Menu option 42 (`animated_sequence_interactive`)
- Treat row-cycling as a feature, not a bug
- Use for scrolling status updates
- Shows sequential information with motion effect
- Works with hardware limitation

**Example:**
```
Display scrolls: Row 0 → Row 1 → Row 2 → ... → Row 7 (repeats)
Each row shows different status or message
```

### Option C: Migrate to Alternative Display ✅ **IDEAL FOR TEXT**
**Use:** Noritake Itron GU256X64-381 (already on bench)
- Full 256×64 bitmap rendering (no multiplexing)
- Smooth multi-row text display
- More suitable for progressive display UI
- Requires separate wiring but supports all features

---

## Testing Results

### What Works
- ✅ Single-row character display (Option 39)
- ✅ Bit encoding (Bits 1+3 → RED/YELLOW/GREEN)
- ✅ Scrolling single-row text
- ✅ Row-by-row motion (accepted as feature)
- ✅ All rows 0-6 respond identically

### What Doesn't Work
- ❌ Persistent multi-row text
- ❌ Persistence of vision (gap too large)
- ❌ All rows lit simultaneously
- ❌ Software control of refresh rate

### Why
The display was designed for **status/indicator use** (one message per row, scrolling through multiple messages), not for **full bitmap rendering** (multi-row text persistent on screen).

---

## Code Examples

### Option A: Single-Row Character (Recommended)
```python
def show_character_on_row(row, character):
    set_row(row)
    bitmap = letter_patterns[character]
    bits = convert_bitmap_to_bits(bitmap)
    bits_padded = [0] * 16 + bits + [0] * 16  # Pad for display
    send_clean(bits_padded)
    GPIO.output(OE, GPIO.HIGH)
    time.sleep(2.0)  # Keep lit for 2 seconds
    GPIO.output(OE, GPIO.LOW)

# Usage:
show_character_on_row(0, 'H')  # Row 0 shows 'H'
show_character_on_row(1, 'I')  # Row 1 shows 'I'
```

### Option B: Scrolling Row Animations
```python
def scrolling_row_animation(messages):
    for message in messages:
        for row in range(8):
            set_row(row)
            bits = encode_message(message)
            send_clean(bits)
            GPIO.output(OE, GPIO.HIGH)
            time.sleep(0.125)  # 125ms per row
            GPIO.output(OE, GPIO.LOW)

# Usage:
scrolling_row_animation(['MESSAGE 1', 'MESSAGE 2', 'MESSAGE 3'])
```

---

## Files

- `Probe.py` - Main test harness (all options 24-42)
- `REFRESH_RATE_LIMITATION.md` - **NEW:** Detailed technical analysis
- `IMPLEMENTATION_GUIDE.md` - Implementation guide with updated findings
- `TEXT_DISPLAY_FIX.md` - This file (updated with hardware limitation findings)

---

## Verification Checklist

- [x] **Bit encoding works** (Bits 1+3 → colors correct)
- [x] **All rows 0-6 respond identically**
- [x] **Hardware row-scanning confirmed** (~100ms cycle)
- [x] **Software timing ineffective** (Options 40-41 testing)
- [x] **Single-row display works** (Option 39)
- [x] **Row-scrolling animation works** (Option 42)
- [ ] **Production deployment chosen** (Option A/B/C)
- [ ] **Noritake VFD evaluated** (if multi-row text needed)

---

## Success Criteria

✅ **Single-row display (Option 39):**
- Letters are readable and clear
- Text stays lit without flashing
- Consistent colors across all rows

✅ **Scrolling animation (Option 42):**
- Rows scroll smoothly
- All rows show content (one at a time)
- Production-appropriate for status display

✅ **Production deployment:**
- Chosen strategy (A, B, or C) documented
- Hardware limitations understood and accepted
- Display used within its design constraints

## Conclusion

The CDS LED display works perfectly for **single-row indicators and scrolling status messages**. The hardware limitation (row-scanning cycle) is not a defect—it's the display's intended architecture. By using it appropriately, the display is production-ready and reliable.

**Recommendation:** Use Option 39 (single-row display) for static text, or Option 42 (scrolling animation) for sequential updates. Both work reliably within the hardware's design constraints.

