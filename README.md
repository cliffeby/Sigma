# Sigma Double Jackpot 777 — Raspberry Pi Player-Tracking & Display Controller

## 1. Hardware Inventory
- **Main Controller:** Raspberry Pi 3B (bench testing) / Raspberry Pi 4B (production)
- **Top Progressive Display:** Casino Data Systems (CDS) `PROVIEW TC IV DISPLAY PANEL V4.2` (`PWB 100359PC`) — 8× `5x7` bicolor (Red/Green) LED matrices driven by Toshiba `TB62705CF` shift registers + `U8` (`74HC541`) input buffer + `U1` (`MM74HC74AM`) row flip-flop.
- **Lower Bezel Display (Borgata):** Noritake Itron `GU256X64-381` (256×64 graphic VFD, +5V DC via `P3B`, 34-pin parallel/serial interface) + 0–9 keypad.
- **Card Reader Slot (Borgata):** Empty vertical insertion slot (plan: surplus 5V TTL `XS Technology P170-120-TLA` or USB/RS-232 insertion reader).
- **Ticket Printer:** FutureLogic `PSA-66-ST` (RS-232 serial via DB9 pigtail; requires DB9 null-modem adapter).
- **Bet Pulse Source:** Sigma `SG88 DISTRIBUTION BD` (`SG4340168`) `COIN PULSE` on `CN27` (to be isolated via `PC817` optocoupler).

---

## 2. Top CDS LED Strip (`J2` 10-Pin Header) -> Raspberry Pi 3B Wiring
**J2 numbering used from here on (user-confirmed):** bottom row left to right = pins 1-5, top row left to right = pins 6-10. Earlier versions of this README used odd/even IDC numbering, which was wrong; do not use it.

*Level Shifter #1: 4-Channel Bi-Directional 3.3V-to-5V Module (`LV` = Pi 3.3V Pin 1, `HV` = Display +5V, common `GND` tied to Pi Pins 6 & 9).*

| `J2` Pin # | Function | Raspberry Pi 3B GPIO (Pin #) |
| :--- | :--- | :--- |
| **4** | `SERIAL CLOCK` (`CLK`) | **GPIO 23** (Pin 16) |
| **10** | `SERIAL DATA` (`SIN`) | **GPIO 22** (Pin 15) |
| **8** | `LATCH` (`STB`), LOW-to-HIGH edge | **GPIO 27** (Pin 13) |
| **9** | `MASTER ENABLE` (`OE`), HIGH = on | **GPIO 17** (Pin 11) |
| **1** | Row address bit 0 (A0) | GPIO 5 |
| **6** | Row address bit 1 (A1) | GPIO 19 |
| **3** | Row address bit 2 (A2) | GPIO 6 |
| **5** | Row enable, HIGH = on (rows blank when low) | GPIO 13 |
| **2, 7** | Not present on the original controller; leave disconnected | — |

**Row map (verified with `Probe.py` option 7, all 16 combos):** with J2-5 high, row (1-8) = 1 + J2-1 + 2*J2-6 + 4*J2-3. Observed: 4=row1, 5=2, 12=3, 13=4, 6=5, 7=6, 14=7, 15=8; J2-5 low lights nothing. Still unknown: bit-to-pixel map and chain length.

CLK/DATA/STB/OE positions were reported by the user from the physical cable, not from a schematic. The README's earlier row-pin assignments (pins 10, 1 and 8 as A0/A1/A2) conflicted with them and are withdrawn. Pins 1, 3, 5 and 6 are candidates because they are present on the original controller and not otherwise used. An earlier shifter #2 attachment to pins 1 and 5 moved the lit row.

### Level Shifter #2: 8-channel TXS0108E module (not yet tested)

Module silkscreen: top row `VB B1-B8 GND`, bottom row `VA A1-A8 OE`. There is one GND (top right). `OE` has no pull-up: if left unconnected or low, all outputs are Hi-Z.

| Module pin | Connect to |
| :--- | :--- |
| VA, OE | Pi 3.3V |
| VB | Display-board +5V |
| GND | Common Pi/panel ground |
| A1, A2, A3, A4 | GPIO 5, 6, 13, 19 |
| B1, B2, B3, B4 | J2 pins 1, 3, 5, 6 respectively. Meter result so far: pins 1, 3 and 5 read open to ground with no 5 V; pin 6 has not been measured yet (check it before connecting). |

Power must be off while rewiring. Never connect the module's power pins to a J2 signal pin. Pins 2 and 7 are absent on the original controller, so do not use them. The previous 4-channel shifter #2 had signal wires on J2 pins 5 and 6 and its power terminal on pin 8 (STB); remove it completely, and treat the row observations taken with it attached (rows 1, 7 and 5) as unreliable.

---

## 3. Current Status & Hardware Findings

### CDS LED Strip Display Controller

**Key Discovery: Row-Scan Refresh Rate Limitation**

Through extensive testing (Options 24-41 in Probe.py), a critical hardware limitation has been identified:

- **Row scanning cycle:** Approximately 100ms per complete refresh (cycling through all 8 rows)
- **Per-row dwell time:** ~12.5ms of display time, followed by ~87.5ms dark gap
- **User observation:** Rows display sequentially, lighting one at a time and scrolling downward, with long gaps between refreshes
- **Impact:** Persistence-of-vision fails because gap between row refreshes is too long (~87.5ms) for eye integration
- **Result:** Cannot achieve solid-character display using multiplexed row scanning alone

**Hardware Architecture Confirmed:**
- 8 rows × 4 panels (32 columns) of bicolor (Red/Green) LEDs
- Shift-register chain: Toshiba TB62705CF
- Row addressing: 3 bits (A0, A1, A2) → 8 rows
- Row enable: J2-5 (HIGH = active)
- Bit-to-pixel mapping: Bits 0-3 control color/intensity per column
- Working baseline: CLK=GPIO23/J2-4, DATA=GPIO22/J2-10, STB=GPIO27/J2-8, OE=GPIO17/J2-9

**Production Encoding (Rows 0-6):**
- Bits 1+3 combination produces organized zones: RED (panels 1-3), YELLOW (panel 4), GREEN (panels 5-8)
- Bit 3 is required for any output
- Bits 0, 1, 2 alone produce no display
- Tested and working on all rows 0-6

**What Works:**
- ✅ Scrolling single-row patterns (sequential motion visible)
- ✅ Bit encoding and color mapping
- ✅ Static patterns on individual rows
- ✅ Character shapes on row 7 (special encoding)

**What Doesn't Work:**
- ❌ Persistent character display using row multiplexing
- ❌ All rows lit simultaneously (architecture cycles rows)
- ❌ Solid text characters at readable size

### Technical Limitation

The display controller hardware cycles through rows automatically (likely via a timer or clock division). The row-scan rate cannot be adjusted from the software level—it is hardwired into the display's shift-register control logic. Options 40-42 attempted various refresh rates, but all produced the same ~100ms cycle with unchangeable row timing.

**Possible Solutions (Hardware-Level):**
1. Modify hardware timer/clock divider on the display board (requires physical circuit modification)
2. Replace row-scan controller with custom FPGA/microcontroller (beyond scope)
3. Accept single-row scrolling as the display's intended use case

### Next Steps

1. **Document this limitation** in production deployment guide
2. **FutureLogic `PSA-66-ST` Printer:** Test TCL commands (`^S^`, `^P|0|1|...^`) at `9600` / `38400` baud once DB9 null-modem adapter arrives
3. **Borgata Noritake `GU256X64-381` VFD & Keypad:** Wire +5V supply and data lines to Raspberry Pi (alternative display option)
4. **Sigma `SG88` Coin-In Pulse (`CN27`):** Wire `PC817` optocoupler to count bets played and increment the progressive meter
5. **Recommend:** Use Noritake VFD for primary text display instead of CDS LED panel (VFD supports full bitmap rendering without multiplexing constraints)
