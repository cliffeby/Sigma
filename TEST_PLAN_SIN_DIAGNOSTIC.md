# SIN Diagnostic Test Plan

## Overview
You discovered that **SIN (U7 pin 2) = 0V in all static row configurations**. We're now testing whether CLK/STB/OE affect it, and whether it responds during active CLK pulses at different row selections.

---

## Test Session 1: Option 15b (Diagnostic)

**What it does:**
- Tests if CLK, STB, OE, or DATA pull SIN LOW when held static
- Establishes the baseline for SIN behavior without clocking

**Run it:**
```
$ sudo python Probe.py
Choice: 15b
```

**You will be asked:**
1. CLK=H STB=H OE=H DATA=H → Measure U7 pin 2
2. CLK=L STB=H OE=H DATA=H → Measure U7 pin 2 (pull CLK LOW)
3. CLK=H STB=L OE=H DATA=H → Measure U7 pin 2 (pull STB LOW)
4. CLK=H STB=H OE=L DATA=H → Measure U7 pin 2 (pull OE LOW)
5. CLK=H STB=H OE=H DATA=L → Measure U7 pin 2 (pull DATA LOW)

**What to look for:**
- Does SIN voltage **change from 0V** when any control signal goes LOW?
- If YES → that signal is what gates SIN
- If NO → SIN stays LOW; either held by something else or chain is broken

**Expected outcomes:**
- If any voltage appears (e.g., 2V, 3V, 5V), **note which signal caused it**
- If all stay 0V, **the shift chain input is not responding to static signals**

---

## Test Session 2: Option 16 (Enhanced slowclk)

**What it does:**
- Applies slow CLK pulses at 1-4 different row selections
- Measures SIN during CLK=LOW and CLK=HIGH at each row
- Shows if row addressing affects the shift chain

**Run it:**
```
$ sudo python Probe.py
Choice: 16
```

**You will be asked:**
1. How many different row selections to test? (suggest **2 or 3**)
   - Try rows: **0, 1, and 7** (since you found 0,1 lit row 1 and 1,1 lit row 7)
2. For each row, DATA HIGH and DATA LOW (3 pulses each)
3. At each pulse, measure U7 pins 2, 3, 14

**What to look for:**
- Does **SIN (pin 2) change to non-zero** during CLK=LOW phase?
- Does it **return to 0V** when CLK=HIGH?
- Does the **pattern repeat at different rows**, or is it **the same regardless of row**?

**Expected outcomes:**
- If SIN responds to CLK → shift chain is working, needs clock pulses
- If SIN differs by row → chain behavior depends on row selection
- If SIN stays 0V → shift chain is not responding to CLK either

---

## Data Collection Template

### Option 15b Results:
```
Control Signal State          | U7 pin 2 voltage
-------------------------------------------
CLK=H STB=H OE=H DATA=H      | _____ V
CLK=L STB=H OE=H DATA=H      | _____ V  (difference: _____)
CLK=H STB=L OE=H DATA=H      | _____ V  (difference: _____)
CLK=H STB=H OE=L DATA=H      | _____ V  (difference: _____)
CLK=H STB=H OE=H DATA=L      | _____ V  (difference: _____)
```

### Option 16 Results (for each row):

**Row 0:**
- DATA=HIGH, CLK=LOW → pins 2,3,14: _____
- DATA=HIGH, CLK=HIGH → pins 2,3,14: _____
- DATA=LOW, CLK=LOW → pins 2,3,14: _____
- DATA=LOW, CLK=HIGH → pins 2,3,14: _____

**Row 1:**
(same format)

**Row 7:**
(same format)

---

## Quick Reference: What This Tells Us

| Scenario | Diagnosis |
|----------|-----------|
| Option 15b: One control signal changes SIN | That signal gates the shift chain input |
| Option 15b: All signals leave SIN at 0V | Shift chain input is held LOW by something else |
| Option 16: SIN responds during CLK=LOW | Shift chain is clocking in data properly |
| Option 16: SIN stays 0V even with CLK pulses | Shift chain hardware is not responding |
| Option 16: Different SIN patterns at different rows | Row selection affects shift chain (unexpected) |
| Option 16: Same pattern at all rows | Shift chain is independent of row (expected) |

---

## Next: Report Back

Once you have the measurements, provide them here and we can:
1. Analyze which signal gates SIN
2. Determine if the shift chain is healthy
3. Understand how row selection interacts with the shift chain
4. Plan the next diagnostic phase
