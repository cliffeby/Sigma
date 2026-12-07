# Sigma Double Jackpot 777 — Raspberry Pi Player-Tracking & Display Controller

## 1. Hardware Inventory
- **Main Controller:** Raspberry Pi 3B (bench testing) / Raspberry Pi 4B (production)
- **Top Progressive Display:** Casino Data Systems (CDS) `PROVIEW TC IV DISPLAY PANEL V4.2` (`PWB 100359PC`) — 8× `5x7` bicolor (Red/Green) LED matrices driven by Toshiba `TB62705CF` shift registers + `U8` (`74HC541`) input buffer + `U1` (`MM74HC74AM`) row flip-flop.
- **Lower Bezel Display (Borgata):** Noritake Itron `GU256X64-381` (256×64 graphic VFD, +5V DC via `P3B`, 34-pin parallel/serial interface) + 0–9 keypad.
- **Card Reader Slot (Borgata):** Empty vertical insertion slot (plan: surplus 5V TTL `XS Technology P170-120-TLA` or USB/RS-232 insertion reader).
- **Ticket Printer:** FutureLogic `PSA-66-ST` (RS-232 serial via DB9 pigtail; requires DB9 null-modem adapter).
- **Bet Pulse Source:** Sigma `SG88 DISTRIBUTION BD` (`SG4340168`) `COIN PULSE` on `CN27` (to be isolated via `PC817` optocoupler).

---

## 2. Top CDS LED Strip (`J2` 10-Pin Header) -> Raspberry Pi 3B Wiring (VERIFIED)
*Level Shifter #1: 4-Channel Bi-Directional 3.3V-to-5V Module (`LV` = Pi 3.3V Pin 1, `HV` = Display +5V, common `GND` tied to Pi Pins 6 & 9).*

| `J2` Physical Position (Notch Top) | `J2` Pin # | Confirmed Function | Level Shifter | Raspberry Pi 3B GPIO (Pin #) |
| :--- | :--- | :--- | :--- | :--- |
| **Bottom-4** (`B4`) | **Pin 7** | **`SERIAL CLOCK` (`CLK`)** | `HV4` <- `LV4` | **GPIO 23** (Pin 16) |
| **Bottom-3** (`B3`) | **Pin 5** | **`SERIAL DATA` (`SIN`)** | `HV3` <- `LV3` | **GPIO 22** (Pin 15) |
| **Bottom-2** (`B2`) | **Pin 3** | **`LATCH` (`STB` — latches `LOW -> HIGH`)** | `HV2` <- `LV2` | **GPIO 27** (Pin 13) |
| **Top-2** (`A2`) | **Pin 4** | **`MASTER ENABLE` (`OE` — held `HIGH` = ON)** | `HV1` <- `LV1` | **GPIO 17** (Pin 11) |
| **Top-4** (`A4`) | **Pin 8** | **`ROW ADDRESS A2` (`4's place` / Row Enable)** | Direct tie | **Display Board `+5V`** |
| **Top-5** (`A5`) | **Pin 10** | **`ROW ADDRESS A0` (`1's place`)** | *(Shifter #2)* | **GPIO 5** (Pin 29) — *Next* |
| **Bottom-1** (`B1` / `Pin 6`) | **Pin 1** | **`ROW ADDRESS A1` (`2's place`)** | *(Shifter #2)* | **GPIO 6** (Pin 31) — *Next* |
| **Top-1** (`A1`), **Bottom-5** (`B5`) | **Pins 2, 9** | Unused / Unconnected | — | Unconnected |

---

## 3. Current Status & Next Steps
1. **CDS LED Strip (`J2`):** Column shifting, latching, and bicolor Red/Green output verified on Row 5 (`Case B` stripe pattern `R, R, _, G, Y, Y, G, _`). Next: connect Level Shifter #2 to `J2` Pins `10` (`A0`), `1` (`A1`), and `8` (`A2`) to scan all 7 rows (`000`–`110`) and render 5×7 text/progressive jackpot values.
2. **FutureLogic `PSA-66-ST` Printer:** Test TCL commands (`^S^`, `^P|0|1|...^`) at `9600` / `38400` baud once DB9 null-modem adapter arrives.
3. **Borgata Noritake `GU256X64-381` VFD & Keypad:** Wire +5V supply and data lines to Raspberry Pi.
4. **Sigma `SG88` Coin-In Pulse (`CN27`):** Wire `PC817` optocoupler to count bets played and increment the progressive meter.
