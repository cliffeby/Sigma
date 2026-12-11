# Production Row Encoding Scheme (Rows 0-6)

**Tested on:** Row 0 (representative of Rows 0-6)  
**Display:** 8 panels × 8 LEDs (64 total columns per row)  
**Bit depth:** 4 bits per column (bits 0, 1, 2, 3)

---

## Critical Difference from Row 7

**Row 7 (earlier testing):**
- Bits 0, 1, 2 → YELLOW (simple, all three identical)
- Bit 3 → Complex mix

**Rows 0-6 (production rows):**
- Bits 0, 1, 2 → BLANK (inert without Bit 3)
- Bit 3 → Complex mix

**Key rule:** On production rows, **Bit 3 is the primary control bit**. Bits 0, 1, 2 only matter when combined with Bit 3.

---

## Single Bit Results

| Bit | Result | Pattern |
|-----|--------|---------|
| **Bit 0** | BLANK | No visible output (inert) |
| **Bit 1** | BLANK | No visible output (inert) |
| **Bit 2** | BLANK | No visible output (inert) |
| **Bit 3** | Complex | Panels 1-3: alternating red dots; Panel 4: yellow/green alternating; Panels 5-8: all green |

---

## Two-Bit Combinations

| Bits | Result | Pattern |
|------|--------|---------|
| **0+1** | BLANK | No output (both inert) |
| **0+2** | BLANK | No output (both inert) |
| **0+3** | Complex | Panels 1-3: alternating red/green; Panel 4: green/yellow alternating; Panels 5-8: all green |
| **1+2** | BLANK | No output (both inert) |
| **1+3** | **ORGANIZED ZONES** | Panels 1-3: ALL RED; Panel 4: ALL YELLOW; Panels 5-8: ALL GREEN |
| **2+3** | Alternating | Panels 1-3: alternating yellow; Panel 4: perfect R-G-R-G-R-G-R-G; Panels 5-8: all green |

**Key insight:** Bits 1 and 2 have different effects when combined with Bit 3!

---

## Three-Bit Combinations

| Bits | Result | Pattern |
|------|--------|---------|
| **0+1+2** | BLANK | No output (all inert without Bit 3) |
| **0+1+3** | Alternating | Panels 1-3: alternating RED/YELLOW; Panel 4: ALL YELLOW; Panels 5-8: ALL GREEN |
| **0+2+3** | Alternating | Panels 1-3: alternating YELLOW/GREEN; Panel 4: alternating RED/BLANK; Panels 5-8: ALL GREEN |
| **1+2+3** | Alternating | Panels 1-3: alternating YELLOW/RED; Panel 4: ALL YELLOW; Panels 5-8: ALL GREEN |

**Key insight:** Bit 0 adds alternation pattern to the zones!

---

## All Four Bits (0+1+2+3)

| Pattern | Result |
|---------|--------|
| **All 1s** | Panels 1-3: ALL YELLOW; Panel 4: ALL RED; Panels 5-8: ALL GREEN |

---

## Production Encoding Rules for Rows 0-6

### Rule 1: Bits 0, 1, 2 Are Inert Alone
- **Without Bit 3:** No visible output
- **Example:** Bit 0 alone = BLANK, Bits 0+1 = BLANK, Bits 0+1+2 = BLANK

### Rule 2: Bit 3 Is the Primary Control Bit
- **Bit 3 alone** produces the base complex pattern
- **Bits 1+3 or 2+3** modify the pattern
- **All bits 0+1+2+3** produce the final organized zones

### Rule 3: Bit 1 Creates RED Zone (with Bit 3)
- **Bit 1 alone** = BLANK
- **Bits 1+3** = Organized zones (RED panels 1-3, YELLOW panel 4, GREEN panels 5-8)
- **Bits 1+2+3** = Alternating YELLOW/RED panels 1-3, then organized zones

### Rule 4: Bit 2 Creates ALTERNATING Pattern (with Bit 3)
- **Bit 2 alone** = BLANK
- **Bits 2+3** = Alternating patterns (YELLOW, then R-G-R-G, then GREEN)
- **Bits 0+2+3** = Alternating patterns with different colors

### Rule 5: Bit 0 Adds Alternation (with Bits 1+3 or 2+3)
- **Bits 0+1+3** = Alternating RED/YELLOW instead of solid RED
- **Bits 0+2+3** = Alternating YELLOW/GREEN instead of solid YELLOW
- **All bits** create the most organized zones (YELLOW, RED, GREEN)

---

## Panel Zones (All Bits Set)

When all bits 0+1+2+3 are set:

```
Panel 1: ALL YELLOW
Panel 2: ALL YELLOW
Panel 3: ALL YELLOW
Panel 4: ALL RED
Panel 5: ALL GREEN
Panel 6: ALL GREEN
Panel 7: ALL GREEN
Panel 8: ALL GREEN
```

This is the **most organized and clear pattern**, useful for:
- Testing/validation
- Bright status indicators
- Full-brightness display

---

## Practical Production Strategy

**For solid color display:**
- **All RED:** Use bits that activate red zones
- **All YELLOW:** Set all bits (0+1+2+3)
- **All GREEN:** Use Bits 1+3 (panels 5-8) or Bits 2+3 (panels 5-8)

**For alternating/dynamic display:**
- **Alternating patterns:** Use Bits 0+1+3, 0+2+3, 2+3
- **Complex multi-color:** Use Bit 3 alone or combinations

**For data display:**
- Use different bit combinations per column to encode different values
- Bit 3 is essential (without it, no output)
- Bits 0, 1, 2 act as modifiers/controllers

---

## Row 7 Note

Row 7 has completely different encoding and shows scrolling behavior. Keep Row 7 separate or investigate for special purposes (animated display, status feedback, etc.).

---

## Summary Table (All 15 Tests)

| Test | Bits | Panels 1-3 | Panel 4 | Panels 5-8 | Key Feature |
|------|------|------------|---------|-----------|-------------|
| 1 | 0 | BLANK | BLANK | BLANK | Inert |
| 2 | 1 | BLANK | BLANK | BLANK | Inert |
| 3 | 2 | BLANK | BLANK | BLANK | Inert |
| 4 | 3 | Alt red dots | Y/G alt | GREEN | Base complex |
| 5 | 0+1 | BLANK | BLANK | BLANK | Inert |
| 6 | 0+2 | BLANK | BLANK | BLANK | Inert |
| 7 | 0+3 | Alt R/G | G/Y alt | GREEN | Bit 0 effect |
| 8 | 1+2 | BLANK | BLANK | BLANK | Inert |
| 9 | 1+3 | RED | YELLOW | GREEN | **Clean zones** |
| 10 | 2+3 | Alt YEL | R-G-R-G | GREEN | Alternating |
| 11 | 0+1+2 | BLANK | BLANK | BLANK | Inert |
| 12 | 0+1+3 | Alt R/Y | YELLOW | GREEN | Bit 0 adds alt |
| 13 | 0+2+3 | Alt Y/G | Alt R/blank | GREEN | Bit 0 adds alt |
| 14 | 1+2+3 | Alt Y/R | YELLOW | GREEN | Bits 1+2 combo |
| 15 | 0+1+2+3 | YELLOW | RED | GREEN | **Most organized** |

