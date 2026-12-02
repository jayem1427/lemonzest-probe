# Design notes - rev 0.5

One board. It drops onto the front standoffs of `probe mule v201` and is the whole probe: **6-layer, 0.8 mm**
(signals / ground / signals / signals / ground / signals), 23.5 x 20.3 mm with the lower tab.
[feedback-review.md](feedback-review.md) lists every review point and what was done with it, and
[limitations.md](limitations.md) says what this design can be trusted for.

Status: fully routed (0 unconnected), schematic and board match, electrical rule check clean. The remaining
rule-check items and the design-logic checks are listed in [logic-checks.md](logic-checks.md), which is
generated from the files. Nothing has been built.

It carries: MSPM0G3519 MCU, 2x MLX90394, LIS2DW12, BQ25155 charger / power path, TPS7A02 regulator, USB-C
(charge only), cell pads, two status LEDs, four IR LEDs, zero button, Tag-Connect pads, and a wired test output.

## What changed in rev 0.5 (shopkeeper's answers of 2026-12-02)

- **The rear board is gone.** Its files are in `hardware/archive/rev0.4.1-board-B/`.
- **Four wide-angle IR LEDs** (Everlight IR19-21C/TR8, 0603, 940 nm) at the left and right edges, 9.9 mm from the
  centre line and just above the lower screws: D3 and D4 on the front, D5 and D6 directly behind them on the
  back. They replace the two at the top edge and the two side-firing parts. "Lower outer edge" was read as this
  position; it is the lowest place on the outer edges that is not under a screw head.
- **The wired test output is on this board** (J2, four holes): Q4 and R26 give an open-drain output rated 30 V.
- **The gold wordmark is in the fabrication files**: letter-shaped solder-mask openings over ground copper on the
  front of the tab (`hardware/tools/wordmark.py`). Order **black solder mask and ENIG finish**. The letters are
  1.15 mm tall and sit above z = 28.05 mm, because the body's bottom ring hides the board below z = 28.0. They
  start 1.75 mm left of centre and run right: one via has to stay on the tab and sits to their left.
- Firmware is unchanged (0.4.1); the MCU pin map is the same.

How the layout was made: the rev 0.4.1 tracks were kept wherever a net did not change, the changed nets were
autorouted, the SWCLK tracks were put back from rev 0.4.1 (the router could not lay that net), and the tab was
edited by hand to clear the front copper (`hardware/tools/tab_edit.py`). `layout.py` alone does not reproduce
this board.

"Outer face" = KiCad F.Cu (faces away from the probe). "Inner face" = B.Cu (faces the mechanism).
Board coordinates: KiCad (100 + u, 137 - v) mm, where u/v are the Fusion X/Z of the probe.

## Power

```
USB-C VBUS --> BQ25155 IN            BAT <--> cell pads J4
               BQ25155 PMID --+--> TPS7A02 --> VDD 1.8 V  (MCU, accelerometer, charger I2C pull-ups)
                              +--> status LEDs, IR LEDs, J2 pin 1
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
- **One FET (Q3) for all four IR LEDs**, each with its own 33R resistor.
- **IR LEDs:** two on the front and two on the back, at the left and right edges (see above). The front pair
  looks away from the probe. The back pair looks past the body: the board overhangs the flat it is mounted on
  by about 3 mm each side, and the LEDs sit in that overhang. How much of their light the body blocks is not
  measured; test 5.4 covers it.
- **IR current.** Four LEDs at about 80 mA each is about 0.32 A, nine times the cell's capacity per hour. The
  LEDs must only be pulsed. The 22 uF capacitors carry short pulses (see [simulation.md](simulation.md)).
- **Cell pads J4** (B- square pad, B+ round pad, both marked). The cell negative goes through R23
  (0R) to ground. U7, R22 and C18 are an XB6042 protector that is **not fitted**: to use it, fit those three
  and remove R23. Fitted, it adds about 1.5 uA (k1's figure), more than twice the whole sleep budget.
- **No charge LED.** Charge state is read from the BQ25155.
- **Accelerometer on SPI** on the always-on rail. It moved to the inner face to make room. R14 (100k pull-down on
  its interrupt line) is not fitted.
- **No SOT packages.** Chip-scale parts are accepted in this revision (BQ25155, 0.4 mm pitch, 20 balls).
- **Kept clear behind the sensors:** the outer face has no parts within 2 mm of the centre line below
  the MCU, as shopkeeper asked (room for a mu-metal patch). This is now checked by a script.

## Wired test output (J2)

1x4 holes on 1.27 mm pitch, left bare for wires: 1 PMID, 2 open-drain output, 3 TRIG_OUT (1.8 V logic), 4 GND.

Pin 2 is the drain of Q4 (CSD17381F4, 30 V). It pulls to ground while the probe is touching; R26 holds the gate
low when the MCU is off. It is there for bench and machine tests before a receiver exists.

## Fit to `probe mule v201`

- Outline, the three mounting holes and the two sensor positions are taken from the model and re-checked by
  `checks.py` (`hardware/tools/mech_v201.json` holds the numbers). The lower tab is 0.75 mm shorter than in rev 0.3.
- Standoffs hold the inner face 5 mm off the body. The cell in the model sits 2.4 mm behind the inner face on
  the USB side; the tallest inner-face part there is 1 mm.
- The board placed in the model touches nothing but its standoffs. Screw heads and standoffs are 3.5 mm across;
  `checks.py` tests every pad, and every outer-layer signal track and via, against them. One ground track on
  the inner face runs under the lower-left standoff, which the rule allows.
- The body's bottom ring stands 0.3 mm in front of the tab and reaches z = 28.0 mm. Anything meant to be seen
  on the tab has to be above that.
- After any change to the board, export it and place it in the Fusion model again. The outline, hole and sensor
  checks passed on rev 0.4 while R24 sat under a screw.

## MCU pin map (VQFN-32)

| Pin | Port | Net | Pin | Port | Net |
|---|---|---|---|---|---|
| 1 | PA0 | SDA1 (lower sensor) | 17 | PA13 | MAG2_INT |
| 2 | PA1 | SCL1 | 18 | PA14 | ACC_CS |
| 3 | NRST | reset (10k, 10 nF, Tag-Connect) | 19 | PA15 | SCL2 (upper sensor) |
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

PA9 / PA11 were picked for routing. TI's header shows both are clock-only pins for the hardware I2C, so the
charger bus is software I2C; its traffic is slow set-up and status. PA18 (zero button) is also the ROM
bootloader's invoke pin, so the firmware does not use the button to wake from SHUTDOWN.

## Rules used

0.127 mm tracks, 0.1 mm clearance, 0.45 / 0.3 mm vias. Copper to edge 0.25 mm. **One via-in-pad**: BQ25155 ball D3 (/LP) is an inner ball, reached by a 0.3 mm pad /
0.15 mm drill via in the pad.

## Rebuilding

`hardware/tools/`: `mklib.py` -> `draw_sch.py A --install` -> create the board from the schematic -> `layout.py`
-> `route.py` -> `tab_edit.py` -> `wordmark.py` -> `post.py zones` -> `marks.py` -> `keepout.py` -> `export.sh` -> `panel.py` + `export_panel.py`
-> `checks.py` -> `mech_dxf.py` -> `silk_mockup.py`.
