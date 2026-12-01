# Design notes - rev 0.4.1

Board A drops onto the front standoffs of `probe mule v201` and is the whole probe. Board B is an optional
back board. Both are **6-layer, 0.8 mm** (signals / ground / signals / signals / ground / signals).
Rev 0.4 follows the discussion of 2026-11-30; [feedback-review.md](feedback-review.md) lists every point and
what was done with it, and [limitations.md](limitations.md) says what this design can be trusted for.

Status: both boards fully routed (0 unconnected), schematic and board match, electrical rule check clean. The
remaining rule-check items and the design-logic checks are listed in [logic-checks.md](logic-checks.md), which is
generated from the files. Nothing has been built.

| Board | Position | Size | Carries |
|---|---|---|---|
| **A** | front, -Y side | 23.5 x 20.3 mm with the lower tab | MSPM0G3519 MCU, 2x MLX90394, LIS2DW12, BQ25155 charger / power path, TPS7A02 regulator, USB-C (charge only), cell pads, status LEDs, 4 IR LEDs, zero button, Tag-Connect pads |
| **B** (optional) | back, +Y side | 23.5 x 17.8 mm | 2 rear-facing IR LEDs, open-drain test output |

"Outer face" = KiCad F.Cu (faces away from the probe). "Inner face" = B.Cu (faces the mechanism).
Board coordinates: KiCad (100 + u, 137 - v) mm, where u/v are the Fusion X/Z of the probe (board B uses u = -X).

## Power

```
USB-C VBUS --> BQ25155 IN            BAT <--> cell pads J4 (board A)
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
- **One FET for every IR LED.** It is on board A; the cathode line crosses the link to board B's two LEDs.
- **IR LEDs on board A:** D3 and D4 face forward on the outer face (top edge). D5 and D6 are right-angle parts
  on the inner face that fire out of the left and right edges. Shopkeeper asked for LEDs "front AND back of
  the pcb at the edges"; an LED on the inner face that pointed backward would look straight into the probe
  body, so the inner-face pair fires sideways instead. Coverage is not measured; by geometry the gap is the
  wedge directly behind the probe, which board B's two LEDs fill if it is fitted.
- **IR current.** Six LEDs at about 80 mA each is close to 0.5 A, which is 13 times the cell's capacity per
  hour. The LEDs must only be pulsed. The 22 uF capacitors carry short pulses (see the logic checks).
- **Cell pads J4 on board A** (B- square pad, B+ round pad, both marked). The cell negative goes through R23
  (0R) to ground. U7, R22 and C18 are an XB6042 protector that is **not fitted**: to use it, fit those three
  and remove R23. Fitted, it adds about 1.5 uA (k1's figure), more than twice the whole sleep budget.
- **No status LED on board B**, no charge LED. Charge state is read from the BQ25155.
- **Accelerometer on SPI** on the always-on rail. It moved to the inner face to make room. R14 (100k pull-down on
  its interrupt line) is not fitted.
- **No SOT packages.** Chip-scale parts are accepted in this revision (BQ25155, 0.4 mm pitch, 20 balls).
- **Kept clear behind the sensors:** the outer face of board A has no parts within 2 mm of the centre line below
  the MCU, as shopkeeper asked (room for a mu-metal patch). This is now checked by a script.

## Link to the optional board B (J2 on A, J1 on B)

1x4 holes on 1.27 mm pitch: 1 PMID, 2 IR_K (IR LED cathodes), 3 TRIG_OUT, 4 GND.

Board A drives every one of these, so it works with nothing connected. The holes take four thin wires. In
`probe mule v201` the body behind J2 is solid, so a straight pin header from board to board does not fit; the
wires have to run through the window in the body. k1's preferred link (a flex with DF40 connectors) is not
designed here; see [limitations.md](limitations.md).

## Fit to `probe mule v201`

- Outline, the three mounting holes and the two sensor positions are taken from the model and re-checked by
  `checks.py` (`hardware/tools/mech_v201.json` holds the numbers). The lower tab is 0.75 mm shorter than in rev 0.3.
- Standoffs hold the inner face 5 mm off the body. The cell in the model sits 2.4 mm behind the inner face on
  the USB side; the tallest inner-face part there is 1 mm.
- Board B is hidden in the model, which shows a printed battery shell in its place. Placed in the model, board B
  overlaps that shell across its whole area, so the two cannot be fitted together as drawn
  ([board-b-decision.md](board-b-decision.md)).
- Board A placed in the model touches nothing but its standoffs. Screw heads and standoffs are 3.5 mm across;
  `checks.py` tests every pad, and every outer-layer signal track and via, against them. Rev 0.4 failed that
  test (R24 and one via under the lower-left head); rev 0.4.1 moved them.
- After any change to board A, export it and place it in the Fusion model again. The outline, hole and sensor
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

Board A: 0.127 mm tracks, 0.1 mm clearance, 0.45 / 0.3 mm vias. Board B: 0.15 mm tracks and clearance, 0.5 / 0.3 mm
vias. Copper to edge 0.2 mm. **One via-in-pad**: BQ25155 ball D3 (/LP) is an inner ball, reached by a 0.3 mm pad /
0.15 mm drill via in the pad.

## Rebuilding

`hardware/tools/`: `mklib.py` -> `draw_sch.py A|B --install` -> create the board from the schematic -> `layout.py`
-> `route.py` -> `post.py zones` -> `marks.py` -> `keepout.py` -> `export.sh` -> `panel.py` + `export_panel.py`
-> `checks.py` -> `mech_dxf.py` -> `silk_mockup.py`.
