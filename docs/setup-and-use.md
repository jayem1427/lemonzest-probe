# Setup and use

> **Rev 0.4 note.** This page was written for rev 0.1 and has not been fully revised. Differences that matter: board A works alone and the cell solders to J4 on board A (square pad = B-, round pad = B+); board B is optional and joins on four wires (1 PMID, 2 IR_K, 3 TRIG_OUT, 4 GND); the wired output J3 on board B is two holes (output, ground); there is no USB data, so settings and logs go through the debugger; the battery pads are square = B-, round = B+; a new cell leaves the charger in ship mode until USB is plugged in once.

Everything here describes the intended procedure for an **unbuilt, untested** design. Follow
[test-plan.md](test-plan.md) on the first unit rather than trusting these steps blindly.

## 1. Assemble the electronics

1. **Populate both boards** from the BOMs in `hardware/docs/<board>/`. Sensors, test pads and small passives are on the inner faces.
2. **Link the boards** with eight wires, about 20 mm long, between the two 1x8 hole rows (J2 on board A, J1 on board B). Hole 1 is the top hole on both boards, and the rows line up when the boards face each other, so every wire runs straight across.

   | Hole | Signal | Hole | Signal |
   |---|---|---|---|
   | 1 | VBUS (USB 5 V) | 5 | IR_TX |
   | 2 | GND | 6 | TRIG_OUT |
   | 3 | VBAT | 7 | LED_B |
   | 4 | +3V3 | 8 | CHG_STAT |

3. **Connect the battery.** The LIR1040 cell has two wire leads. Solder them into J2 on board B, the two holes 3.6 mm apart on the battery side of the board. The silkscreen marks them **B+** (positive, lower hole, square pad) and **B-** (negative). Getting this backwards will damage the charger and protection chips.
4. **Wake the protection chip.** After a cell is first connected, the DW01A can stay switched off. Plug in USB once; the charger wakes it and the 3.3 V rail comes up.
5. **Flash the firmware** now, while the inner face of board A is still reachable: see [flashing.md](flashing.md).

## 2. Mount on the probe

1. Board A goes on the front standoffs with the two sensors facing the magnet; the tab points down toward the stylus. Board B goes on the back, on the battery-clip side.
2. Board A is 0.8 mm thick, so its three screws sit 0.2 mm further out than drawn in `probe v218`.
3. Route the link wires down the side opposite the battery, outside the spring.
4. Push the stylus through its full travel by hand and check that nothing touches the piston or the wires.

## 3. Wire the test output to the machine

J3 on board B (three holes, bottom edge):

| Hole | Function |
|---|---|
| 1 | Probe output. Open collector: pulled to ground while the probe is touching. |
| 2 | Ground. Connect to the controller's input ground. |
| 3 | 5 V in (optional). Powers and charges the probe through the cable instead of USB. |

- The controller input needs a pull-up to its own logic supply (5 - 24 V). Most probe inputs have one.
- The signal is **active low**. In LinuxCNC, GRBL and similar, set the probe input as "normally open / active low" (invert it if a touch reads as released).
- Test with the stylus by hand and watch the controller's input indicator before running any probing cycle.

## 4. First power-up and threshold

1. Plug in USB and open the serial port (any terminal). Type `status`: expect `sensors=ok accel=ok`.
2. With the stylus free, type `zero`, then `stream 1`. Each line is `time_us, ax, ay, az, bx, by, bz, metric, triggered`. Let it run a few seconds and note the largest `metric` value at rest: that is the noise.
3. Type `stream 0`. Set the threshold to about six times the noise: `thr 60` (the default is 60 counts).
4. Deflect the stylus fully and note `metric` near the end of travel. Set the over-travel alarm a little below that: `ot 6000`.
5. Type `save` to keep the settings.

| Command | Meaning |
|---|---|
| `status` | State, settings, sample period, battery voltage, charging |
| `zero` | Take the current rest position as zero |
| `thr <n>` / `ot <n>` | Trigger threshold / over-travel level, in sensor counts |
| `on <n>` / `off <n>` | Samples needed to trigger / to release |
| `ir <0\|1>` | IR transmit off / on |
| `stream <0\|1>` | Raw data stream for measurements |
| `save` / `defaults` | Store settings / load factory defaults |
| `sleep` | Sleep now |
| `dfu` | Reboot into the bootloader for an update |

## 5. Day-to-day use

- **Wake:** pick the probe up, let the tool changer move it, or press the button. It re-zeroes itself on waking, so keep the stylus clear of the part for the first second.
- **Zero:** press the button with the stylus free if the green LED shows it armed but it triggers too early or too late.
- **Sleep:** after 2 minutes with no touch, button press or motion. It never sleeps while USB power is present.
- **Charge:** plug in USB-C (or feed 5 V into J3). The orange LED on board B is on while charging. A full charge of the 35 mAh cell takes about 2 hours at 21 mA.

| Light | Meaning |
|---|---|
| Green, short blink every 2 s | Armed |
| Green steady | Zeroing |
| Red (board A) and green (board B) on | Touching |
| Red and green blinking fast | Over-travel: stop and back off |
| Red and green blinking together slowly | Sensor fault |
| Orange (board B) | Charging |

## Known limits of this revision

- The IR output is a placeholder (bursts of 38 kHz carrier); there is no receiver or protocol yet. Use the wired output.
- Over-travel is shown by the LEDs and IR only; the wired output simply stays asserted.
- Thresholds are in raw sensor counts, not microns, until the sensitivity is measured (test plan stage 3).
