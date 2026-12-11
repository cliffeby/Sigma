# LED Display Encoding Scheme - Verified

**Tested on:** Row 7 (default test row)  
**Display:** 8 panels × 8 LEDs (64 total columns per row)  
**Bit depth:** 4 bits per column (bits 0, 1, 2, 3)

---

## Single Bit Results

| Bit | Result | Pattern |
|-----|--------|---------|
| **Bit 0** | YELLOW | All 56 columns yellow, edge case at wrap: 1 yellow + 7 green in panel 8 |
| **Bit 1** | YELLOW | All 56 columns yellow, edge case at wrap: 1 yellow + 7 green in panel 8 |
| **Bit 2** | YELLOW | All 56 columns yellow, edge case at wrap: 1 yellow + 7 green in panel 8 |
| **Bit 3** | Complex | Panels 1-3: yellow; Panels 4-8: mix of RED, YELLOW, GREEN, BLANK |

**Key insight:** Bits 0, 1, 2 are functionally equivalent when alone—all produce YELLOW.

---

## Two-Bit Combinations

| Bits | Result | Pattern |
|------|--------|---------|
| **0+1** | YELLOW | Identical to Bit 0 alone |
| **0+2** | YELLOW | Identical to Bit 0 alone |
| **0+3** | YELLOW | Identical to Bit 0 alone (Bit 0 dominates) |
| **1+2** | Complex | Similar to Bit 3 but different distribution; RED, YELLOW, GREEN, BLANK in panels 4-8 |
| **1+3** | Complex | Panels 1-3: yellow; Panels 4-8: mix of RED, YELLOW, GREEN, BLANK (different from Bit 3 alone) |
| **2+3** | Complex | Panels 1-3: yellow; Panel 4: perfect alternating R-G-R-G-R-G-R-G; Panels 5-8: mix |

**Key insights:**
- Bit 0 **dominates when present** with Bit 3 (overrides complex encoding)
- Bits 1 or 2 **enable Bit 3's effects** (allow complex colors to show)
- Bits 1+2 produce a distinct complex pattern

---

## Three-Bit Combinations

| Bits | Result | Pattern |
|------|--------|---------|
| **0+1+2** | YELLOW | Identical to Bit 0 alone (Bit 0 still dominates) |
| **0+1+3** | Complex | Panels 1-3: yellow; Panels 4-8: complex mix (Bit 1 enables Bit 3, overrides Bit 0) |
| **0+2+3** | Complex | Panels 1-3: yellow; Panels 4-8: complex mix (Bit 2 enables Bit 3, overrides Bit 0) |
| **1+2+3** | Complex | Panels 1-3: yellow; Panel 4: ALL RED (special case); Panels 5-8: complex mix |

**Key insights:**
- When Bits 1 OR 2 are present **with Bit 3**, they **override Bit 0's dominance**
- Bits 1+2+3 produces a **distinctive ALL RED in Panel 4**
- Bit 0+1+2 without Bit 3 is still just YELLOW

---

## All Four Bits (0+1+2+3)

| Pattern | Result |
|---------|--------|
| **All 1s** | Panels 1-3: yellow; Panel 4: ALL RED; Panel 5: Y + 7R; Panels 6-7: ALL RED; Panel 8: 2R + 6 blank |

---

## Alternating Pattern Test (Bit 0 vs Bits 1+3)

Pattern: `[1, 0, 0, 1]` repeated (alternates between Bit 0 only and Bits 1+3)

**Result:** Columns alternate between:
- Bit 0 columns → YELLOW
- Bits 1+3 columns → Complex RED/GREEN/YELLOW mix

Shows **clean color transitions** between encoding schemes.

---

## Encoding Rules Summary

### Rule 1: Bit 0 Dominance
- **Bit 0 alone** → YELLOW
- **Bits 0+1** → YELLOW (Bit 0 wins)
- **Bits 0+2** → YELLOW (Bit 0 wins)
- **Bits 0+3** → YELLOW (Bit 0 wins, overrides complex encoding)
- **Bits 0+1+2** → YELLOW (Bit 0 still dominant)

### Rule 2: Bits 1 or 2 Enable Bit 3
- **Bit 3 alone** → Complex mix (RED/YELLOW/GREEN/BLANK)
- **Bits 1+3** → Complex mix (enabled by Bit 1)
- **Bits 2+3** → Complex mix (enabled by Bit 2, produces alternating patterns)
- **Bits 0+1+3** → Complex mix (Bit 1 overrides Bit 0's dominance)
- **Bits 0+2+3** → Complex mix (Bit 2 overrides Bit 0's dominance)

### Rule 3: Bits 1+2+3 Special Case
- **Bits 1+2+3** produces **ALL RED in Panel 4** (unique marker)
- Rest of display: complex mix with YELLOW, RED, GREEN, BLANK

### Rule 4: All Bits Set (0+1+2+3)
- Panels 1-3: YELLOW
- Panels 4-7: Mostly RED
- Panel 8: Sparse (RED + BLANK)

---

## Practical Encoding Strategy

**To produce YELLOW across entire row:**
- Send all 0s (all bits LOW)
- Or send Bit 0 only
- Or send Bits 0+1, 0+2, 0+1+2

**To produce complex multi-color pattern:**
- Send Bit 3 alone
- Or send Bits 1+3 or 2+3
- Or send combinations with Bits 1 or 2 present to enable Bit 3 effects

**To produce mostly RED:**
- Send all bits (0+1+2+3)

**To mark a special location (ALL RED Panel 4):**
- Send Bits 1+2+3

---

## Edge Cases & Observations

1. **Panel 8 wrap-around:** When all bits are LOW (all yellow), Panel 8 shows 1 yellow + 7 green (possible overflow/wrap artifact)

2. **Bits 2+3 creates ordered alternation:** Panel 4 shows perfect R-G-R-G-R-G-R-G, different from other combinations

3. **Consistency:** All tests repeated the same patterns, suggesting reliable, deterministic encoding

4. **Row 7 Specific:** All testing done on Row 7; results may differ on other rows

---

## Next Steps

- Test other rows (0-6) to verify encoding consistency
- Create intentional display patterns using this encoding
- Develop production data format that leverages this encoding scheme
