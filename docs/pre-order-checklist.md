# Pre-order checklist - rev 0.2

Nothing here has been built. Work through this list before sending files to a fab.

## Must check

1. **MCU pin functions.** The pin assignment was made from the MSPM0G3507 datasheet. The MSPM0G3519 has the same
   32-pin layout, but confirm each function used (I2C0 on PA0/PA1, I2C1 on PA15/PA16, UART0 TX on PA10, SPI0 on
   PA4/PA5/PA6, ADC on PA25, wake on PA17/PA18) in the G3519 datasheet.
2. **Battery polarity.** J2 on board B: square pad = B-, round pad = B+, both marked in the legend. This was
   swapped from rev 0.1 on shopkeeper's note. Confirm against the battery clip before soldering a cell.
3. **Sensor range.** The MLX90394 measures up to +/-50 mT. Check the field of the magnet (N35 or N42, with the
   final gap) at both sensor positions stays inside that.
4. **Footprints drawn by hand.** MLX90394 (UTDFN-6 1.5 x 2 mm, from the Melexis outline drawing) and the TI
   FemtoFET F4 (from TI's land pattern). The XB6042 uses KiCad's generic 1 x 1 mm UDFN-4; compare it with the
   XySemi package drawing. Print at 1:1 or check against real parts.
5. **Parts not in JLCPCB stock:** MSPM0G3519SRHBR (order from TI; MSPM0G3507SRHBR, C20618748, is stocked and fits)
   and MLX90394RLD-AAA-000-RE. Stocked: LIS2DW12TR C189624, CSD17381F4 C2869182, MCP73831T-2ACI/MC C411870,
   XB6042Q2SV C2759999, TPS62840YBGR C2071139, GT-USB-7010ASV C2988369.
6. **No firmware exists for this revision.** See [flashing.md](flashing.md).

## Worth knowing

7. **Magnetometer supply from a pin.** Two MLX90394 peak at roughly 5 mA each during a Z conversion. The pin is
   rated 20 mA, but measure the rail droop with both converting.
8. **Battery sense** (10M / 4.7M) draws about 0.3 uA all the time and reads 1.34 V at 4.2 V. Leave R9 unfitted if
   that current matters more than a battery reading.
9. **Charge termination.** The system runs from the cell while charging, so the charger may not see current fall
   below its termination point and will hold 4.2 V. The cell protector cuts at 4.275 V.
10. **Protector trip current** is about 0.4 A. Two IR LEDs pulse at roughly 70 mA each per board, so 280 mA with
    both boards firing together. That is close enough to check on the bench.
11. **Gold wordmark.** The black/gold look is still a mock-up; the fabrication files have no wordmark. ENIG has a
    nickel layer and the tab is directly behind the lower sensor - test before committing.
12. **Tiny parts.** The FemtoFETs are 1.0 x 0.6 mm with 0.15 mm pads, the regulator is a 6-ball 0.5 mm part.
    Confirm the assembler accepts them; JLCPCB adds X-ray inspection for these.
13. **Board B is 0.2 mm thicker than in `probe v218`** (0.8 mm instead of 0.6 mm) and grows toward the battery
    clip. Check the clip still fits.
14. **Design-rule leftovers:** courtyard overlaps between close parts, a Tag-Connect alignment hole inside a
    mounting-hole keep-out ring, one thin ground spoke on the USB shell. No shorts, no clearance errors, no
    unconnected nets.
15. **3D models.** Link and output holes show as pin headers; they are bare wire holes. The magnetometer and
    FemtoFET models are scaled stand-ins.
16. **No ESD protection** on the USB-C VBUS or the wired output.
