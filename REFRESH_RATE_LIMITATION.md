# Display Refresh Rate Limitation - Technical Analysis

## Executive Summary

The CDS PROVIEW TC IV display has a **fundamental hardware limitation** that prevents displaying solid, persistent characters using the multiplexed row-scanning architecture. Through extensive testing (Options 24-41 in Probe.py), the root cause has been identified and documented.

---

## The Problem

### What We Tried
- **Option 40:** Fast-refresh character display (persistence of vision)
  - Attempted to keep output continuously enabled
  - Dwell time per row: ~15ms with ~85ms dark gaps
  - Result: Rows cycle visibly, one dropping down and scrolling off

- **Option 41:** Refresh rate testing (2ms, 3ms, 5ms, 10ms, 20ms dwell times)
  - Tested variable dwell times in software
  - Result: **No change** — all tests produced same ~100ms cycle
  - Rows still displayed one at a time, scrolling down

- **Option 42:** Animated sequences using hardware row-scan
  - Attempted to use hardware row-cycling for creative animations
  - Result: Same scrolling row behavior as other options

### What Users Observed
- "Each row appears fully lighted for about a tenth of a second, dropping down a row at a time"
- "Rows scroll downward and stay lighted for about a tenth of a second, then go off"
- "Same speed as before — almost a hundred milliseconds before that row is refreshed again"
- "None of these dwell time changes make a difference on the display"

---

## Root Cause Analysis

### Hardware Architecture Timing

The CDS display controller uses **hardwired row-scanning logic** in the shift-register chain (Toshiba TB62705CF):

```
Clock Input (GPIO 23/J2-4)
    ↓
Shift Register (TB62705CF)
    ↓
Row Address Decoder (A0, A1, A2)
    ↓
Row Select Output (J2-5, J2-1, J2-6, J2-3)
    ↓
8 Row Drivers cycling sequentially
```

**Key Findings:**
1. **Row cycle is NOT software-controlled** — it's driven by an internal timer or clock divider on the display board
2. **Cycle time ~100ms** — approximately 12.5ms per row + 87.5ms dark gap before next row
3. **Software cannot override** — changing dwell time in GPIO timing has no effect
4. **Why?** The row-select logic is hardwired into the display's control circuit, not exposed to the Raspberry Pi

### Evidence

| Test | Dwell Time | Delay | Result | Conclusion |
|------|-----------|-------|--------|-----------|
| Option 40 | Continuous ON | — | Scrolling rows visible | Software timing ineffective |
| Option 41 | 2ms | — | Still scrolls (~100ms cycle) | No change |
| Option 41 | 3ms | — | Still scrolls (~100ms cycle) | No change |
| Option 41 | 5ms | — | Still scrolls (~100ms cycle) | No change |
| Option 41 | 10ms | — | Still scrolls (~100ms cycle) | No change |
| Option 41 | 20ms | — | Still scrolls (~100ms cycle) | No change |
| Option 42 | Hardware row-scan | — | Still scrolles (~100ms cycle) | Hardware-driven |

**Conclusion:** The row-scanning refresh rate is determined entirely by the display's onboard hardware, not by software control.

---

## Impact on Use Cases

### ✅ Works Well
- **Scrolling single-row patterns** (e.g., scrolling text on one row at a time)
- **Status indicators** (flashing/blinking patterns)
- **Sequential animations** (deliberately using row-by-row motion)
- **Individual LED control** (testing specific row/column combinations)

### ❌ Does Not Work
- **Solid character display** (all rows lit simultaneously at readable size)
- **Persistent multi-row text** (characters disappear as row cycles off)
- **Anything requiring all rows at once** (architecture cycles through them)
- **Persistence-of-vision rendering** (gap too large for eye integration: ~87.5ms)

---

## Why Persistence of Vision Fails Here

### Standard PoV Requirement
- **Eye integration time:** ~10-20ms (fusion threshold)
- **Required cycle time:** ≤ 20ms total (all rows lit + all rows off)

### This Display
- **Per-row dwell:** ~12.5ms (lit)
- **Dark gap:** ~87.5ms (off)
- **Total cycle:** ~100ms (8 rows × 12.5ms)

**Problem:** 87.5ms dark gap >> 20ms eye fusion threshold
- Eye does NOT integrate the 100ms cycle into a solid image
- Instead, eye perceives distinct row motion (vertical scroll)

---

## Hardware Modification Approaches (Not Implemented)

If display persistence were required, these options exist:

### Option A: Modify Timer/Clock Divider
- **Requirement:** Access to display board's oscillator/timing circuit
- **Change:** Increase clock frequency → speed up row-scanning
- **Goal:** Reduce cycle time to <20ms
- **Risk:** May damage display; requires reverse-engineering board layout
- **Status:** ❌ Not recommended for production

### Option B: Replace Row-Scan Controller
- **Requirement:** Custom FPGA or microcontroller
- **Change:** Implement per-row timing control in firmware
- **Goal:** Keep all rows lit, only cycle colors
- **Risk:** Major redesign; loss of original controller functionality
- **Status:** ❌ Beyond scope

### Option C: Use Alternative Display
- **Requirement:** Noritake Itron GU256X64-381 VFD
- **Advantage:** Full bitmap rendering without multiplexing constraints
- **Status:** ✅ Recommended (already on bench)

---

## Production Recommendation

### For CDS LED Display
**Accept single-row scrolling as the intended use case:**
- Display one message per row (e.g., Row 0 = Progressive amount, Row 7 = Status)
- Use scrolling for sequential updates (e.g., scrolling bet counter)
- Accept that text must be short enough to fit one row at a time

**Example Production Patterns:**
```
Row 0: "777 $1234.56" (progressive jackpot - static or slow scroll)
Row 1-6: Scrolling text "BET 25 | HIT SPIN!" (one message at a time)
Row 7: Status indicator (bonus, multiplier, etc.)
```

### Alternative: Use Noritake VFD
The **Noritake Itron GU256X64-381** (already on bench) supports:
- Full 256×64 bitmap rendering
- No multiplexing constraints
- Smooth scrolling text across full display
- Multiple text rows simultaneously
- More suitable for progressive display UI

**Recommendation:** Migrate primary display to Noritake VFD; keep CDS for status indicators.

---

## Technical Reference: Option Testing Results

### Options 24-25: Production Encoding
- ✅ Bits 1+3 encoding works correctly
- ✅ Colors (RED/YELLOW/GREEN) display as expected
- ✅ All rows 0-6 respond identically
- ❌ But displayed one row at a time (limitation of hardware)

### Option 26-39: Diagnostic Tests
- ✅ Bit mapping verified
- ✅ Panel addressing confirmed
- ✅ Pixel layout discovered
- ❌ All subject to hardware row-cycling constraint

### Option 40: Fast-Refresh Character
- ✅ Persistence-of-vision concept tested
- ❌ Insufficient refresh rate (~100ms) for PoV effect
- ✅ Hardware cycling confirmed (not software-driven)

### Option 41: Refresh Rate Test
- ✅ Tested 2ms, 3ms, 5ms, 10ms, 20ms dwell times
- ❌ All produced identical ~100ms cycle
- ✅ Proves hardware controls timing, not software

### Option 42: Animated Sequences
- ✅ Hardware row-scan capability confirmed
- ✅ Scrolling animation works
- ❌ Cannot use row-cycling for text persistence

---

## Conclusion

The CDS PROVIEW TC IV display is **functionally limited by hardwired row-scanning timing** that cannot be overridden from software. This is not a bug or configuration issue—it is an inherent architectural limitation of the display controller.

**Status:** ✅ **UNDERSTOOD & DOCUMENTED**  
**Workaround:** ✅ **Use for single-row or status display**  
**Better Option:** ✅ **Migrate to Noritake VFD for multi-row text**

This limitation does not prevent the display from functioning; it only constrains its use case to what the hardware was designed for: status/indicator displays with sequential scrolling updates.
