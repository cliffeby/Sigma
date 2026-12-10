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

## 3. Current Status & Next Steps
1. **CDS LED Strip (`J2`):** `Rg_final.py` Case B previously showed a red/green stripe pattern, and `Refresh_high.py` candidate 23/24 (with DATA and CLK swapped from the working baseline) showed a moving green dot. These are useful observations, not proof of a complete row/address map. The user reports an eight-row panel. Earlier `Probe.py` row results (rows 1, 7 and 5) were taken with a miswired shifter #2 (see above) and are unreliable.
   - Working baseline: CLK=GPIO23/J2-4, DATA=GPIO22/J2-10, STB=GPIO27/J2-8, OE=GPIO17/J2-9. Do not resume pin-permutation tests.
   - Next: remove the old shifter #2, wire the TXS0108E as above, then run `Probe.py` option 7 (scan all 16 combinations of J2 pins 1/3/5/6 via GPIO 5/6/13/19) and record which row lights for each combination.
2. **FutureLogic `PSA-66-ST` Printer:** Test TCL commands (`^S^`, `^P|0|1|...^`) at `9600` / `38400` baud once DB9 null-modem adapter arrives.
3. **Borgata Noritake `GU256X64-381` VFD & Keypad:** Wire +5V supply and data lines to Raspberry Pi.
4. **Sigma `SG88` Coin-In Pulse (`CN27`):** Wire `PC817` optocoupler to count bets played and increment the progressive meter.
