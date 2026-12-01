# Pre-order checklist - rev 0.4

Nothing here has been built. Work through this list before sending files to a fab, and read
[limitations.md](limitations.md) first. Run `hardware/tools/checks.py` after any change; its current output is
[logic-checks.md](logic-checks.md).

## Questions for the people who know

1. **Shopkeeper: do board B and the printed battery shell fit together?** `probe mule v201` hides the back board
   and shows a shell in its place.
2. **Shopkeeper: where do the cell wires come through?** J4 is on the left of board A (outer-face view), beside
   the zero button. The cell in the model sits on the USB side.
3. **Shopkeeper: IR LEDs.** Two face forward and two fire out of the left and right edges from the inner face.
   Is that what "front AND back of the pcb at the edges" meant?
4. **k1: status LED turn-off.** The LEDs sit between PMID (up to 4.2 V on battery, 4.5 V on USB) and a 1.8 V pin.
   Blue or white needs about 2.3 V to conduct, which leaves almost no margin: expect a faint glow on USB. By the
   same sum a red LED (about 1.5 V) would stay lit, although the review said red is probably fine.
5. **k1: capacitors under bias.** The 22 uF (PMID) and 2.2 uF parts are 6.3 V types on 4 to 5 V nets. Are the
   real values enough for the BQ25155, or should they be 10 V or 16 V parts in a larger case?

## Must check

6. **BQ25155 footprint and via-in-pad.** The 20-ball, 0.4 mm pitch footprint was drawn from the ball map. Ball D3
   (/LP) has a 0.3 mm / 0.15 mm via in the pad. Confirm the fab accepts that, and compare the footprint with
   TI's land pattern.
7. **Side-firing IR LED footprint.** D5 and D6 are Kingbright APA3010F3C-GX on KiCad's KPA-3010 footprint (the
   older name of the same case, as far as could be told). Check it against the APA3010 datasheet, and check that
   the lens, not the back, faces the board edge.
8. **Other script-drawn footprints:** MLX90394, TI FemtoFET F4. Print at 1:1 or check against parts.
9. **MCU pin functions.** Taken from the MSPM0G3507 datasheet. Confirm for the G3519: I2C0 on PA0/PA1, I2C1 on
   PA15/PA16, UART0 TX (with IrDA) on PA10, SPI0 on PA4/PA5/PA6, and whether PA9/PA11 can be a third I2C.
10. **Cell polarity.** J4 on board A: square pad = B-, round pad = B+, both marked in silkscreen.
11. **Cell protection.** The protector U7 is not fitted; R23 bypasses it. With an unprotected cell the only
    protection is the BQ25155's under-voltage cut-off and current limit. To fit the protector: fit U7, R22, C18,
    remove R23, and accept about 1.5 uA more sleep current.
12. **IR current.** All six LEDs together draw about 0.5 A while on. Firmware must only pulse them. Reduce the
    six 33R resistors if the cell or the charger's current limit objects.
13. **Sensor range.** MLX90394 measures up to +/-50 mT. Check the magnet's field at both sensors.
14. **Parts to order in** (not found in JLCPCB stock): MSPM0G3519SRHBR, MLX90394RLD-AAA-000-RE, BQ25155YFPR,
    TPS7A0218PDQNR. JLCPCB can order from TI. The side-firing LED showed about 2000 in stock.
15. **No firmware exists for this revision.** See [flashing.md](flashing.md).

## Worth knowing

16. **Sleep current.** The budget is 577 nA (charger 460, regulator 25, MCU 92), inside k1's 700 nA. Keeping the
    accelerometer running for wake-on-motion adds about 380 nA and takes it to roughly 960 nA.
17. **First power-up.** The BQ25155 goes to ship mode when a cell is connected. Plug in USB once, or short
    Tag-Connect pad 6 to pad 5.
18. **Charge current** is 10 mA by default (about 0.3C for a 36 mAh cell). Firmware can change it.
19. **Link to board B** is four soldered wires. A straight pin header does not fit `probe mule v201`: the body is
    solid behind J2.
20. **Charger close to the upper sensor.** The BQ25155 is 3.4 mm to the side of the upper magnetometer, and the
    IR pulse current passes through it. Firmware should not take a reading during an IR pulse.
21. **Track width.** Power nets are routed at the same 0.127 mm as signals.
22. **R21 and U6 are alternatives**, as are R23 and U7. The logic checks fail if both of a pair are fitted.
23. **Gold wordmark** is still a mock-up; the "SENSOR REV 0.4" text in the mock-up sits partly under a part, and
    the B+ / B- legend on board A touches the MCU outline.
24. **Tiny parts.** FemtoFETs with 0.15 mm pads and a 0.4 mm pitch chip-scale charger: X-ray inspection applies.
25. **Rule-check leftovers:** courtyard overlaps between close parts, a Tag-Connect hole inside a mounting-hole
    keep-out, one thin ground spoke. No shorts, clearance errors or open nets.
26. **No ESD protection** on USB VBUS or the wired output.
