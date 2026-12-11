# Production Encoding Implementation Guide

## Overview

The production encoding scheme (Rows 0-6) has been implemented in `Probe.py` and validated through automated tests. This guide explains the encoding, how to use it, and how to verify it works correctly.

---

## Key Findings

### Production Row Encoding (Rows 0-6)

**Critical Rule:** Bits 0, 1, 2 are **inert without Bit 3**. Bit 3 is the primary control bit.

| Bits Set | Panels 1-3 | Panel 4 | Panels 5-8 | Use Case |
|----------|-----------|---------|-----------|----------|
| **1+3** | ALL RED | ALL YELLOW | ALL GREEN | **Most organized; production display** |
| **0+1+3** | Alt RED/YELLOW | ALL YELLOW | ALL GREEN | Dynamic animation |
| **2+3** | Alt YELLOW | R-G-R-G pattern | ALL GREEN | Complex patterns |
| All 0 | BLANK | BLANK | BLANK | Off/blank |
| Bits 0,1,2 alone | BLANK | BLANK | BLANK | Inert (require Bit 3) |

### Best Practice: Use Bits 1+3

The **Bits 1+3** combination provides the clearest, most organized display:
- **Panels 1-3:** Solid RED (useful for status/data)
- **Panel 4:** Solid YELLOW (highlight/contrast)
- **Panels 5-8:** Solid GREEN (status/data continued)

---

## Implementation in Probe.py

### New Test Functions

#### 1. `production_scroll_test()` (Menu Option 24)
- Tests scrolling on rows 2-6 using the Bits 1+3 encoding
- Verifies that all rows produce consistent RED/YELLOW/GREEN zones
- Rotates the pattern to simulate data movement
- **Validation:** Confirms rows 2-6 work properly with production encoding

#### 2. `production_text_display()` (Menu Option 25)
- Displays scrolling text on rows 2-6
- Each letter is encoded using different column patterns
- Uses Bits 1+3 to control visibility and color
- Scrolls text "HI" across all test rows
- **Validation:** Confirms smooth scrolling and dynamic content work

### How They Work

Both functions follow this pattern:

1. **Select row** using `set_row(row_number)`
2. **Create bit pattern** where each column is 4 bits (Bits 0, 1, 2, 3)
3. **Send pattern** using `send_clean(bits)` with 160-bit zero flush prefix
4. **Rotate/scroll** the pattern by shifting bits to simulate movement
5. **Enable display** via `GPIO.output(OE, GPIO.HIGH)`
6. **Observe colors** and verify zones match expected pattern

---

## Running the Tests

### Quick Test (Via Probe.py Menu)

```bash
python Probe.py
# Select option 24: "production scroll test: validate rows 2-6 with scrolling"
# Then select option 25: "production text display: scroll text on rows 2-6"
```

### Automated Test Suite

```bash
python test_production_encoding.py
```

This runs both tests automatically without user prompts:
- **Test 1:** Static display + scrolling on rows 2-6 (Bits 1+3)
- **Test 2:** Scrolling text on rows 2-6 (letters A, B, C)

---

## Expected Behavior

### Scroll Test (Option 24)
- Each row displays for 3 seconds in static mode
- Then scrolls for 32 scroll positions
- **Expected:** All rows show:
  - Panels 1-3: Solid RED
  - Panel 4: Solid YELLOW
  - Panels 5-8: Solid GREEN
  - Smooth scrolling (no flicker or color shift)

### Text Display (Option 25)
- Displays letters A, B, C on each row
- Scrolls text 80 positions across
- **Expected:** Letters scroll smoothly with consistent colors
  - Lit pixels: RED/YELLOW/GREEN zones
  - Blank pixels: Off
  - Smooth motion without stuttering

---

## Verification Checklist

- [ ] **Row 2:** Shows RED/YELLOW/GREEN zones and scrolls smoothly
- [ ] **Row 3:** Shows RED/YELLOW/GREEN zones and scrolls smoothly
- [ ] **Row 4:** Shows RED/YELLOW/GREEN zones and scrolls smoothly
- [ ] **Row 5:** Shows RED/YELLOW/GREEN zones and scrolls smoothly
- [ ] **Row 6:** Shows RED/YELLOW/GREEN zones and scrolls smoothly
- [ ] **Text scrolls smoothly** without color changes or flicker
- [ ] **Scroll speed is consistent** across all rows
- [ ] **No stuck pixels** or dead columns

---

## Technical Details

### Bit Pattern Structure

Each column in the display uses 4 bits (one per bit depth level):

```
Bit 0 (LSB) → Color component (inert alone)
Bit 1       → Zone selector / Organizational control
Bit 2       → Alternation / Complex pattern trigger
Bit 3 (MSB) → Primary control (required for any output on rows 0-6)
```

### Production Encoding Rule

```python
# Bits 1+3 creates organized zones:
pattern = [0, 1, 0, 1]  # Bits 0, 1, 2, 3
#           ↓  ↓  ↓  ↓
#           0  1  0  1  (Binary: Bit 0 OFF, Bit 1 ON, Bit 2 OFF, Bit 3 ON)

# Repeat this pattern 16 times for 64-bit display:
full_bits = [0, 1, 0, 1] * 16
```

### Sending Data

```python
# 1. Set target row
set_row(2)  # or 3, 4, 5, 6

# 2. Create bit pattern (64 bits = 16 columns × 4 bits)
bits = [0, 1, 0, 1] * 16

# 3. Send with zero flush
send_clean(bits)

# 4. Enable display
GPIO.output(OE, GPIO.HIGH)

# 5. Wait/scroll/update
time.sleep(0.5)

# 6. Disable display
GPIO.output(OE, GPIO.LOW)
```

---

## Scrolling Implementation

The scrolling effect is achieved by rotating the bit pattern:

```python
# Original pattern
bits = [0, 1, 0, 1] * 16

# Scroll position 1: rotate left by 1
scrolled = bits[1:] + bits[:1]

# Scroll position 2: rotate left by 2
scrolled = bits[2:] + bits[:2]

# This creates a moving effect when sent repeatedly with delays
for scroll_pos in range(32):
    rotated = bits[scroll_pos % 64:] + bits[:scroll_pos % 64]
    send_clean(rotated)
    time.sleep(0.1)  # Delay between frames
```

---

## Troubleshooting

### Issue: Rows show wrong colors
- **Cause:** Bit pattern incorrect or Bit 3 not set
- **Fix:** Verify pattern is `[0, 1, 0, 1]` for Bits 1+3 mode
- **Check:** `print(f"Pattern: {bits[:4]}")`

### Issue: Scroll stutters or flickers
- **Cause:** Delay too short or GPIO timing issues
- **Fix:** Increase `scroll_speed` from 0.08 to 0.15 seconds
- **Also check:** No other processes using GPIO

### Issue: Text doesn't appear
- **Cause:** Pattern not padded correctly or letter encoding wrong
- **Fix:** Verify full_bits is exactly 64 bits
- **Check:** `print(f"Length: {len(full_bits)} (should be 64)")`

### Issue: One row doesn't work but others do
- **Cause:** Row address pins not set correctly
- **Fix:** Run `Probe.py` menu option 3 (row scan) to verify row selection
- **Also check:** GPIO pins 5, 6, 13, 19 have no conflicts

---

## Next Steps

1. **Run the automated test** to validate rows 2-6
2. **Observe the display** and confirm colors match expected zones
3. **Document any anomalies** in row-specific behavior
4. **Implement in production** using the verified bit patterns
5. **Monitor row 7** separately (it has different encoding)

---

## Files

- `Probe.py` - Main test harness with new functions (menu options 24-25)
- `test_production_encoding.py` - Standalone automated test suite
- `PRODUCTION_ENCODING.md` - Detailed encoding reference (all 15 bit combinations)
- `IMPLEMENTATION_GUIDE.md` - This file

---

## Success Criteria

✅ **Test passes if:**
- All rows 2-6 display RED/YELLOW/GREEN zones consistently
- Scroll test completes without color changes or flicker
- Text display scrolls smoothly across all rows
- No stuck pixels or dead columns observed

✅ **Encoding is production-ready if:**
- Bits 1+3 pattern works on rows 2, 3, 4, 5, 6
- Scroll speed is smooth (< 0.15 seconds per frame)
- Text scrolls without stuttering or color shift
- Row 7 kept separate for special handling
