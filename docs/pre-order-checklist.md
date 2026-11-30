# Pre-order checklist

Nothing here has been built. Work through this list before sending files to a fab.

1. **MLX90393 pinout - verified.** Checked pin by pin against the Melexis datasheet rev 012 (Nov 2025), section 7: all 16 pins and the exposed pad match `hardware/lib/ProbeLib.kicad_sym`. The datasheet recommends tying the unused N/C pins to ground; on this board they float, which it permits.
2. **Surface finish and the gold wordmark.** The intended look is black mask with an ENIG gold "lemonzest" on the tab of board A. ENIG contains a nickel layer, and that tab is directly behind the lower magnetometer - the area kept clear for a mu-metal patch. Nickel there may offset or disturb the sensor. Before committing: test an ENIG board against a HASL/OSP one (test plan stage 3), or move the gold lettering away from the sensors, or print the wordmark in white legend instead.
3. **USB-C part.** Footprint is HRO TYPE-C-31-M-12; the GCT USB4105 has the same pad and peg positions and its 3D model is the one shown. The connector mouth overhangs the board edge by 0.8 mm. Confirm against the part you buy.
4. **IR LEDs.** Footprint is 0603 (e.g. Everlight IR19-21C); 33 ohm gives roughly 70 mA per LED from the cell. Change value/footprint if you pick a side-looking or higher-power emitter.
5. **Protection trip current.** DW01A with two DMN2075U trips at roughly 1 A - far above what a 35 mAh cell should deliver, so it is short-circuit protection only. Over-charge (4.3 V) and over-discharge (2.4 V) cut-offs are the useful part.
6. **Charge termination.** The system runs straight off the cell, so while USB is plugged in and the MCU is awake the charger may never see current fall below its 1.6 mA termination point; it then holds 4.2 V. Have firmware sleep when USB is present but not enumerated.
7. **No USB ESD diode** on D+/D- (space). Add one (USBLC6-2) if this leaves the bench.
8. **ERC** is clean on both schematics (0 violations).
9. **Schematic style.** Each circuit is drawn with real wires and power symbols; named labels carry only the signals that run between blocks (SPI, chip selects, link pins). `hardware/tools/draw_sch.py` draws the sheets and checks every pin against the netlist the boards were routed from.
10. **Sensor orientation.** U1/U2 are both rotated 270 deg on the inner face so the unused-pin side faces the tab edge; firmware must map the chip X/Y/Z axes to the probe axes accordingly.
11. **Rules used.** Board A: 0.127 mm track/space, 0.45/0.3 mm vias (0.3 mm holes avoid a JLCPCB surcharge). Board B: 0.15 mm track/space, 0.55/0.3 mm vias. Copper to edge 0.2 mm.
12. **3D model.** The link/output holes show as pin headers in the STEP; they are bare wire holes.
13. Mounting-hole courtyard overlaps in DRC are the M2 keep-out rings touching neighbours; screw heads (3.8 mm) clear all pads.
14. **Battery polarity.** J2 on board B is marked B+ / B- on both silkscreens. Check the marking against the schematic (pad 1 = VBAT) on the first boards before soldering a cell.
