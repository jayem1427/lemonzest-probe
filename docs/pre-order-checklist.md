# Pre-order checklist

Nothing here has been built. Work through this list before sending files to a fab.

1. **MLX90393 pinout.** KiCad 10 has no MLX90393 symbol, so `hardware/lib/ProbeLib.kicad_sym` holds one drawn from memory of the
   QFN-16 datasheet pinout (1 INT, 2 CS, 3 SCLK, 5 MOSI, 6 MISO, 7 INT/TRIG, 8 VDDIO, 11 A1, 12 A0, 13 VSS, 15 VDD). Compare it with the datasheet PDF posted in the channel.
2. **Surface finish.** ENIG puts nickel next to the magnetometers. Order HASL-LF, OSP or immersion silver for board A.
3. **USB-C part.** Footprint is HRO TYPE-C-31-M-12 with the board edge 2.9 mm in front of the footprint origin; confirm against the part you buy.
4. **IR LEDs.** Footprint is 0603 (e.g. Everlight IR19-21C); 33 ohm gives roughly 70 mA per LED from the cell. Change value/footprint if you pick a side-looking or higher-power emitter.
5. **Protection trip current.** DW01A with two DMN2075U trips at roughly 1 A - far above what a 35 mAh cell should deliver, so it is short-circuit protection only. Over-charge (4.3 V) and over-discharge (2.4 V) cut-offs are the useful part.
6. **Charge termination.** The system runs straight off the cell, so while USB is plugged in and the MCU is awake the charger may never see current fall below its 1.6 mA termination point; it then holds 4.2 V. Have firmware sleep when USB is present but not enumerated.
7. **No USB ESD diode** on D+/D- (space). Add one (USBLC6-2) if this leaves the bench.
8. **ERC** is clean on both schematics (0 violations).
9. **Schematic style.** Each circuit is drawn with real wires and power symbols; named labels carry only the signals that run between blocks (SPI, chip selects, link pins). `hardware/tools/draw_sch.py` draws the sheets and checks every pin against the netlist the boards were routed from.
10. **Sensor orientation.** U1/U2 are both rotated 270 deg on the inner face so the unused-pin side faces the tab edge; firmware must map the chip X/Y/Z axes to the probe axes accordingly.
11. **Rules used.** Board A: 0.127 mm track/space, 0.45/0.25 mm vias. Board B: 0.15 mm track/space, 0.55/0.3 mm vias. Copper to edge 0.2 mm.
12. **3D model.** The USB-C part has no 3D model in the STEP, and the link/output holes show as pin headers; they are bare wire holes.
13. Mounting-hole courtyard overlaps in DRC are the M2 keep-out rings touching neighbours; screw heads (3.8 mm) clear all pads.
