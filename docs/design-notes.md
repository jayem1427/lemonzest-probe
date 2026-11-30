# Design notes - rev 0.3

Two boards that drop onto the standoffs of `probe v218`. Both are **6-layer, 0.8 mm**
(signals / ground / signals / signals / ground / signals). Rev 0.3 follows k1's second review on 2026-11-30;
[feedback-review.md](feedback-review.md) lists every point and what was done with it.

Status: both boards fully routed (0 unconnected), schematic and board match, electrical rule check clean. The
remaining rule-check items and the design-logic checks are listed in [logic-checks.md](logic-checks.md), which is
generated from the files. Nothing has been built.

| Board | Position | Size | Carries |
|---|---|---|---|
| **A** | front, -Y side | 23.5 x 21.0 mm with the lower tab | MSPM0G3519 MCU, 2x MLX90394, LIS2DW12, BQ25155 charger / power path, TPS7A02 regulator, USB-C (charge only), status + IR LEDs, zero button, Tag-Connect pads |
| **B** | back, +Y side (battery clip) | 23.5 x 17.8 mm | battery pads, 2 IR LEDs, open-drain test output |

"Outer face" = KiCad F.Cu (faces away from the probe). "Inner face" = B.Cu (faces the mechanism).
Board coordinates: KiCad (100 + u, 137 - v) mm, where u/v are the Fusion X/Z of the probe (board B uses u = -X).

## Power

```
USB-C VBUS --> BQ25155 IN            BAT <--> cell (board B)
               BQ25155 PMID --+--> TPS7A02 --> VDD 1.8 V  (MCU, accelerometer, charger I2C pull-ups)
                              +--> status LEDs, IR LEDs (both boards)
               BQ25155 LS/LDO ---> MAG_PWR 1.8 V (both magnetometers and their pull-ups), switched over I2C
               BQ25155 VDD ------> R21, not fitted --> VDD   (option: run the MCU from this rail instead of the TPS7A02)
```

- **BQ25155** replaces the separate charger, cell protector, regulator and battery-sense divider. Its defaults were
  read from the datasheet before use: 10 mA charge current, 4.2 V, LS/LDO enabled at 1.8 V, PMID 4.5 V on USB.
  With no firmware at all the board charges the cell and powers the MCU and the sensors.
- **TS** has a fixed 5.1k to ground (stands in for a 10k thermistor at 25 C), so charging is not blocked.
- **/CE, /INT, /PG, ADCIN and the NC ball are left open.** /CE has an internal pull-down (charging enabled).
- **/LP** goes to the MCU (PA7). It must be high for I2C on battery; low puts the charger in its 0.46 uA mode.
- **/MR** goes to Tag-Connect pad 6. The BQ25155 enters ship mode when a cell is first connected; plugging in USB
  or shorting pad 6 to ground for a moment wakes it.
- **Charger I2C** is its own bus (PA9 SDA, PA11 SCL) pulled up to the always-on VDD. It cannot share a sensor bus:
  the sensor buses are pulled up by MAG_PWR, and MAG_PWR can only be switched on over the charger's bus.

## Decisions and why

- **MCU: MSPM0G3519 in VQFN-32** (MSPM0G3507 fits the same pads). The BGA version k1 floated was not used: it is
  0.35 mm pitch and, as he noted, NRST, PA1 and PA5 are one row in.
- **Magnetometers: MLX90394**, I2C address 0x10, one bus each. Supply, decoupling and pull-ups all come from the
  BQ25155 LS/LDO rail.
- **Status LEDs are driven straight from MCU pins**: PMID -> LED -> 10k -> pin. Blue and white were chosen because
  the LED must stay dark with its cathode held near 1.8 V. See the LED rows in [logic-checks.md](logic-checks.md):
  firmware should leave the pin open (not driven high) when the LED is off, and a red LED would not turn off.
- **One FET for all four IR LEDs.** It is on board A; the cathode line crosses the link.
- **No LED on board B**, no charge LED. Charge state is read from the BQ25155.
- **Accelerometer on SPI** on the always-on rail. It moved to the inner face to make room. R14 (100k pull-down on
  its interrupt line) is not fitted.
- **No SOT packages.** Chip-scale parts are accepted in this revision (BQ25155, 0.4 mm pitch, 20 balls).
- **Kept clear behind the sensors:** the outer face of board A has no parts within 2 mm of the centre line below
  the MCU, as shopkeeper asked (room for a mu-metal patch). This is now checked by a script.

## Link between the boards (J2 on A, J1 on B)

1x8 holes on 1.27 mm pitch, same position on both boards:
1 VBUS, 2 GND, 3 BAT, 4 PMID, 5 IR_K (IR LED cathodes), 6 TRIG_OUT, 7 GND, 8 GND.

## MCU pin map (VQFN-32)

| Pin | Port | Net | Pin | Port | Net |
|---|---|---|---|---|---|
| 1 | PA0 | SDA1 (lower sensor) | 17 | PA13 | MAG2_INT |
| 2 | PA1 | SCL1 | 18 | PA14 | ACC_CS |
| 3 | NRST | reset (47k, 10 nF, Tag-Connect) | 19 | PA15 | SCL2 (upper sensor) |
| 4 / 5 | VDD / VSS | 1.8 V / ground | 20 | PA16 | SDA2 |
| 8 | PA4 | MISO | 21 | PA17 | ACC_INT1 |
| 9 | PA5 | MOSI | 22 | PA18 | BTN_ZERO (bootloader invoke) |
| 10 | PA6 | SCK | 23 / 24 | PA19 / PA20 | SWDIO / SWCLK |
| 11 | PA7 | BQ_LP | 25 | PA21 | LED_1 (blue), low = on |
| 12 | PA8 | TRIG_OUT | 26 | PA22 | LED_2 (white), low = on |
| 13 | PA9 | BQ_SDA | 32 | VCORE | 470 nF |
| 14 | PA10 | IR_TX (UART0 TX) | | | |
| 15 | PA11 | BQ_SCL | | | |
| 16 | PA12 | MAG1_INT | | | others unconnected |

PA9 / PA11 were picked for routing. Whether a hardware I2C peripheral reaches them on the G3519 is not confirmed;
the charger traffic is slow set-up and status, so software I2C is enough if not.

## Rules used

Board A: 0.127 mm tracks, 0.1 mm clearance, 0.45 / 0.3 mm vias. Board B: 0.15 mm tracks and clearance, 0.5 / 0.3 mm
vias. Copper to edge 0.2 mm. **One via-in-pad**: BQ25155 ball D3 (/LP) is an inner ball, reached by a 0.3 mm pad /
0.15 mm drill via in the pad.

## Rebuilding

`hardware/tools/`: `mklib.py` -> `draw_sch.py A|B --install` -> create the board from the schematic -> `layout.py`
-> `route.py` -> `post.py zones` -> `marks.py` -> `keepout.py` -> `export.sh` -> `panel.py` + `export_panel.py`
-> `checks.py` -> `silk_mockup.py`.
