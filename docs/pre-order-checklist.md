# Pre-order checklist - rev 0.3

Nothing here has been built. Work through this list before sending files to a fab.
Run `hardware/tools/checks.py` after any change; its current output is [logic-checks.md](logic-checks.md).

## Must check

1. **BQ25155 footprint and via-in-pad.** The 20-ball, 0.4 mm pitch footprint was drawn by hand from the ball map.
   Ball D3 (/LP) has a 0.3 mm / 0.15 mm via in the pad. Confirm the fab accepts that drill size and via-in-pad
   on this stack, and compare the footprint with TI's land pattern.
2. **Status LED turn-off.** The LEDs sit between PMID (up to 4.2 V on battery, 4.5 V on USB) and a 1.8 V pin.
   A blue or white LED needs about 2.3 V before it conducts, which leaves almost no margin: expect a faint glow
   on USB, and drive the pin open rather than high when off. k1 suggested red would also work; by the same sum a
   red LED (about 1.5 V) would stay lit. Worth asking him before ordering.
3. **MCU pin functions.** Taken from the MSPM0G3507 datasheet. Confirm for the G3519: I2C0 on PA0/PA1, I2C1 on
   PA15/PA16, UART0 TX on PA10, SPI0 on PA4/PA5/PA6, and whether PA9/PA11 can be a third I2C.
4. **Battery polarity.** J2 on board B: square pad = B-, round pad = B+, both marked. Confirm against the clip.
5. **No cell protector.** The XB6042 is gone at k1's request; the cell (shopkeeper: "a little lipo", probably
   unprotected) now relies on the BQ25155's under-voltage cut-off and over-current limit.
6. **Sensor range.** MLX90394 measures up to +/-50 mT. Check the magnet's field at both sensors.
7. **Hand-drawn footprints:** BQ25155, MLX90394, TI FemtoFET F4. Print at 1:1 or check against parts.
8. **Parts to order in** (not found in JLCPCB stock): MSPM0G3519SRHBR, MLX90394RLD-AAA-000-RE, BQ25155YFPR,
   TPS7A0218PDQNR. JLCPCB can order from TI.
9. **No firmware exists for this revision.** See [flashing.md](flashing.md).

## Worth knowing

10. **Sleep current.** The budget is 577 nA (charger 460, regulator 25, MCU 92), inside k1's 700 nA. Keeping the
    accelerometer running for wake-on-motion adds about 380 nA and takes it to roughly 960 nA.
11. **First power-up.** The BQ25155 goes to ship mode when a cell is connected. Plug in USB once, or short
    Tag-Connect pad 6 to pad 5.
12. **Charge current** is 10 mA by default (about 0.3C for a 36 mAh cell). Firmware can change it.
13. **Charger close to the upper sensor.** The BQ25155 is 3.4 mm to the side of the upper magnetometer, and IR
    pulses (about 280 mA) pass through it. With the ground layer directly under the tracks the stray field is
    estimated at about 1 uT at the sensor. Firmware should not take a reading during an IR pulse.
14. **Track width.** Power nets are routed at the same 0.127 mm as signals. Resistance is fine for these currents;
    widening VBUS, BAT and PMID by hand would be better practice.
15. **R21 and U6 are alternatives.** Fit R21 only with U6 removed.
16. **Gold wordmark** is still a mock-up; in the mock-up the "SENSOR REV 0.3" text now sits under parts.
17. **Tiny parts.** FemtoFETs with 0.15 mm pads, a 0.4 mm pitch chip-scale charger: X-ray inspection applies.
18. **Board B is 0.2 mm thicker than in `probe v218`** (0.8 mm instead of 0.6 mm).
19. **Rule-check leftovers:** courtyard overlaps between close parts, a Tag-Connect hole inside a mounting-hole
    keep-out, thin ground spokes on two USB pins and one Tag-Connect pad. No shorts, clearance errors or open nets.
20. **No ESD protection** on USB VBUS or the wired output.
