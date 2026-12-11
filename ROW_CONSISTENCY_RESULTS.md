# Row Consistency Check Results

**Date:** 2026-12-11  
**Display:** 8 panels × 8 LEDs (64 columns per row)  
**Test:** 3 key patterns on all 8 rows (0-7)

---

## Summary

**Rows 0-6:** ✅ **CONSISTENT** (identical behavior)
**Row 7:** ⚠️ **ANOMALOUS** (different behavior—scrolling/dynamic)

---

## Rows 0-6 (Consistent Pattern)

### Pattern 1: Bit 0 Only
- **Result:** ALL BLANK
- **Interpretation:** Different from Row 7; Bit 0 does NOT produce yellow on these rows

### Pattern 2: Bits 1+3 (Complex)
- **Result:** First 3 panels = red/green; Panel 4 = yellow; Panels 5-8 = green
- **Interpretation:** Complex color encoding active

### Pattern 3: Bits 1+2+3 (Red Marker)
- **Result:** Panels 1-3 = alternating yellow/red dots; Panels 5-8 = all green
- **Interpretation:** Red marker pattern differs from Row 7

---

## Row 7 (Anomalous)

### Pattern 1: Bit 0 Only
- **Result:** SCROLLING (dynamic dots moving)
- **Interpretation:** Row 7 shows scrolling animation instead of stable pattern
- **Possible causes:** 
  - Timing/feedback issue
  - Daisy-chain overflow/termination
  - Status/diagnostic row
  - Wiring anomaly

### Pattern 2: Bits 1+3 (Complex)
- **Result:** 3 panels yellow + almost-red panel + green in remaining 4 panels
- **Interpretation:** Different color distribution than Rows 0-6

### Pattern 3: Bits 1+2+3 (Red Marker)
- **Result:** (Needs verification)
- **Interpretation:** Likely differs from Rows 0-6

---

## Critical Discovery

**Row 7 behavior during earlier testing (Option 17-19) vs now (Option 21):**
- Earlier: Appeared to give "all yellow" because scrolling settled into yellow state
- Now: Clear scrolling/dynamic behavior visible

**This explains the visual observations** - Row 7 was always scrolling, but we interpreted the settled state as the final pattern.

---

## Production Recommendation

| Row | Status | Recommendation |
|-----|--------|-----------------|
| 0-6 | ✅ CONSISTENT | **Use for production data** |
| 7   | ⚠️ ANOMALOUS  | **Investigate separately or avoid** |

**Rationale:**
- Rows 0-6 show identical, predictable encoding
- Row 7 exhibits dynamic/scrolling behavior not suitable for stable data display
- Six stable rows (0-6) may be intentional design (data rows) vs Row 7 (status/indicator)

---

## Next Steps

1. **Investigate Row 7** - determine if it's:
   - A diagnostic/status row?
   - A wiring issue?
   - A design feature for feedback?

2. **Design production data format** - use Rows 0-6 (6 rows of 64 columns each = 384 total LEDs)

3. **Verify multi-row coordination** - confirm independent row control works

4. **Create final display driver** - format data for 6-row display

---

## Encoding Summary (Rows 0-6 Only)

Based on earlier testing (Row 7) but NOW VERIFIED on stable rows:

**Single Bits (Rows 0-6):**
- Bit 0 → BLANK (not yellow like Row 7)
- Bit 1 → (needs re-verification on Row 0-6)
- Bit 2 → (needs re-verification on Row 0-6)
- Bit 3 → Complex mix

**Key difference:** Bit 0 behavior differs dramatically between Row 7 and Rows 0-6!

**Action:** May need to re-run color decoder (Option 18) on Row 0 to establish correct encoding for production rows.
