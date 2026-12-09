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
*Level Shifter #1: 4-Channel Bi-Directional 3.3V-to-5V Module (`LV` = Pi 3.3V Pin 1, `HV` = Display +5V, common `GND` tied to Pi Pins 6 & 9).*

| `J2` Physical Position (Notch Top) | `J2` Pin # | Confirmed Function | Level Shifter | Raspberry Pi 3B GPIO (Pin #) |
| :--- | :--- | :--- | :--- | :--- |
| **Bottom-4** (`B4`) | **Pin 7** | `SERIAL CLOCK` (`CLK`) — reported working | `HV4` <- `LV4` | **GPIO 23** (Pin 16) |
| **Bottom-3** (`B3`) | **Pin 5** | `SERIAL DATA` (`SIN`) — reported working | `HV3` <- `LV3` | **GPIO 22** (Pin 15) |
| **Bottom-2** (`B2`) | **Pin 3** | `LATCH` (`STB`) — reported working, LOW-to-HIGH edge | `HV2` <- `LV2` | **GPIO 27** (Pin 13) |
| **Top-2** (`A2`) | **Pin 4** | `MASTER ENABLE` (`OE`) — reported working, HIGH = on | `HV1` <- `LV1` | **GPIO 17** (Pin 11) |
| **Top-4** (`A4`) | **Pin 8** | Candidate row signal; function and present +5V tie must be checked before GPIO connection | Proposed shifter #2 | **GPIO 13** (Pin 33), only after electrically isolating from +5V |
| **Top-5** (`A5`) | **Pin 10** | Candidate row signal; not independently verified | Proposed shifter #2 | **GPIO 5** (Pin 29) |
| **Bottom-1** (`B1`) | **Pin 1** | Candidate row signal; not independently verified | Proposed shifter #2 | **GPIO 6** (Pin 31) |
| **Top-1** (`A1`), **Bottom-5** (`B5`) | **Pins 2, 9** | Unknown; leave disconnected pending identification | — | Unconnected |

The four signal assignments above are the working baseline reported during tests; the row-signal names and address interpretation remain unverified. Do not treat the whole table as a confirmed schematic.

### Proposed Level Shifter #2 Wiring (not yet tested)

Use the second 8-channel level shifter for the three candidate row lines only:

| Pi BCM GPIO | Pi physical pin | Level-shifter LV | Level-shifter HV -> J2 | Status |
| :--- | :--- | :--- | :--- | :--- |
| 5 | 29 | Channel 1 | Pin 10 | Proposed |
| 6 | 31 | Channel 2 | Pin 1 | Proposed |
| 13 | 33 | Channel 3 | Pin 8 | Proposed; first disconnect and verify Pin 8 is no longer tied to +5V |

Power must be off while rewiring. Connect level-shifter LV to Pi 3.3V, HV to the panel's +5V supply, and share ground. Leave channels 4–8 unused. Do not connect J2 pins 2 or 9 to GPIO until their functions are identified; in particular, do not drive a possible board output. Check J2 pin 8's existing connection before attaching GPIO13 to avoid tying a GPIO output against +5V.

---

## 3. Current Status & Next Steps
1. **CDS LED Strip (`J2`):** `Rg_final.py` Case B previously showed a red/green stripe pattern, and `Refresh_high.py` candidate 23/24 (with DATA and CLK swapped from the working baseline) showed a moving green dot. These are useful observations, not proof of a complete row/address map. The user reports an eight-row panel. In `Probe.py` row-scan observations, A1,A0 = `0,1` lit row 1 and `1,1` lit row 7; `0,0` and `1,0` lit no row. Pulse-test observations were inconsistent: pulsing A1 with A0 held high and idle low left row 1 lit with row 7 flashing, while the other pulse setups produced no light or a brief row-7 flash. The pulse test has since been adjusted, but these results do not establish row-pin functions.
   - Preserve the known four-signal baseline: CLK=GPIO23/J2-7, DATA=GPIO22/J2-5, STB=GPIO27/J2-3, OE=GPIO17/J2-4. Do not resume pin-permutation tests.
   - Before connecting the proposed second-shifter wiring above, power off and verify the J2 pinout and that J2-8 is disconnected from +5V. Keep J2-2 and J2-9 unconnected until identified.
   - Then test one row/address signal at a time, keeping a repeatable frame and recording the GPIO levels and visible row. Confirm the full row mapping before implementing a scanner or text renderer. The previous all-rows/7-row assumption is not verified.
2. **FutureLogic `PSA-66-ST` Printer:** Test TCL commands (`^S^`, `^P|0|1|...^`) at `9600` / `38400` baud once DB9 null-modem adapter arrives.
3. **Borgata Noritake `GU256X64-381` VFD & Keypad:** Wire +5V supply and data lines to Raspberry Pi.
4. **Sigma `SG88` Coin-In Pulse (`CN27`):** Wire `PC817` optocoupler to count bets played and increment the progressive meter.
