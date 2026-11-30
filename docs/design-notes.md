# Design notes - rev 0.2

Two boards that drop onto the standoffs of `probe v218`. Both are **6-layer, 0.8 mm**
(signals / ground / signals / signals / ground / signals). Rev 0.2 follows the review by k1 and shopkeeper on
2026-11-30; [feedback-review.md](feedback-review.md) lists every point and what was done with it.

Status: both boards fully routed (0 unconnected), schematic and board match, electrical rule check clean.
Remaining design-rule notes are courtyard overlaps between tightly packed parts and one thin ground connection on
the USB shell. Nothing has been built.

| Board | Position | Size | Carries |
|---|---|---|---|
| **A - sensor** | front, -Y side | 23.5 x 21.0 mm with the lower tab | MSPM0G3519 MCU, 2x MLX90394, LIS2DW12 wake accelerometer, USB-C (charge only), status + IR LEDs, zero button, Tag-Connect pads |
| **B - power** | back, +Y side (battery clip) | 23.5 x 17.8 mm | MCP73831 charger, XB6042 cell protector, TPS62840 1.8 V regulator, IR LEDs, status LED, open-drain test output, battery pads |

"Outer face" = KiCad F.Cu (faces away from the probe). "Inner face" = B.Cu (faces the mechanism).
Board coordinates: KiCad (100 + u, 137 - v) mm, where u/v are the Fusion X/Z of the probe (board B uses u = -X).

## Decisions and why

- **MCU: MSPM0G3519 in VQFN-32.** k1's final pick. The MSPM0G3507 has the same 32-pin pinout and is the stocked
  alternative. No crystal is fitted; the internal oscillator is enough without USB. Pin functions were taken from
  the MSPM0G3507 datasheet - confirm them for the G3519 before ordering.
- **Supply: 1.8 V from a TPS62840** (VSET tied to ground selects 1.8 V; 60 nA quiescent). The regulator is on
  board B and feeds board A through link pin 4.
- **Magnetometers: MLX90394**, I2C address 0x10, one bus each so both can be read at once. Their supply, decoupling
  and pull-ups all hang off one 20 mA MCU pin (MAG_PWR), so the sensors draw nothing when the probe sleeps.
- **Accelerometer on SPI**, on the always-on rail, so it does not share a bus with switched-off sensors.
- **LEDs and IR LEDs run from the battery** through TI CSD17381F4 FemtoFETs (rated at 1.8 V gate drive). Every
  gate has a pull-down, so nothing lights while the MCU is unprogrammed or in reset.
- **Charger and protection are separate, firmware-free parts** (MCP73831 in DFN, XB6042Q2SV 1x1 mm). The BQ25190
  k1 proposed is deferred; reasons are in the review page.
- **No SOT packages anywhere.**
- **Zero button** connects PA18 to 1.8 V. PA18 is also the bootloader-invoke pin, so holding the button through a
  reset enters the serial bootloader on PA10/PA11.
- **Kept clear behind the sensors:** the outer face of board A has no parts within 2 mm of the centre line below
  the MCU, as shopkeeper asked (room for a mu-metal patch). Two Tag-Connect alignment holes sit at the edge of
  that strip.

## Link between the boards (J2 on A, J1 on B)

1x8 holes on 1.27 mm pitch, same position on both boards (X = -6.6 mm, Z = 45.5 down to 36.6 mm):
1 VBUS, 2 GND, 3 VBAT, 4 VDD (1.8 V), 5 IR_TX, 6 TRIG_OUT, 7 LED_B, 8 GND.

## MCU pin map (VQFN-32)

| Pin | Port | Net | Pin | Port | Net |
|---|---|---|---|---|---|
| 1 | PA0 | SDA1 (lower sensor) | 17 | PA13 | MAG2_INT |
| 2 | PA1 | SCL1 | 18 | PA14 | ACC_CS |
| 3 | NRST | reset (47k, 10 nF, Tag-Connect) | 19 | PA15 | SCL2 (upper sensor) |
| 4 / 5 | VDD / VSS | 1.8 V / ground | 20 | PA16 | SDA2 |
| 8 | PA4 | MISO | 21 | PA17 | ACC_INT1 (wakes from shutdown) |
| 9 | PA5 | MOSI | 22 | PA18 | BTN_ZERO (wake, bootloader invoke) |
| 10 | PA6 | SCK | 23 / 24 | PA19 / PA20 | SWDIO / SWCLK |
| 12 | PA8 | TRIG_OUT | 25 | PA21 | LED_R |
| 13 | PA9 | LED_B | 26 | PA22 | LED_G |
| 14 | PA10 | IR_TX (UART0 TX, high-drive) | 29 | PA25 | VBAT_SENSE (10M / 4.7M) |
| 15 | PA11 | MAG_PWR (high-drive) | 32 | VCORE | 470 nF |
| 16 | PA12 | MAG1_INT | | | others unconnected |

## Rules used

Board A: 0.127 mm tracks, 0.1 mm clearance, 0.45 / 0.3 mm vias. Board B: 0.15 mm tracks and clearance, 0.5 / 0.3 mm
vias. Copper to edge 0.2 mm. No via-in-pad is needed.

## Rebuilding

`hardware/tools/`: `mklib.py` (custom symbols and footprints) -> `draw_sch.py A|B --install` (draws and verifies the
schematics from `gen_sch.py`) -> create the board from the schematic -> `layout.py` -> `route.py` (Freerouting 1.9,
two ground layers excluded, 120 s timeout with retry) -> `post.py zones` -> `marks.py` -> `export.sh` ->
`panel.py` + `export_panel.py` -> `silk_mockup.py`.
