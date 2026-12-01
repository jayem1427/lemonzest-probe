# Test plan

> **Rev 0.4 note.** Written for rev 0.1. For rev 0.4: board A is tested alone first (the cell and charger are on it); the MCU rail is 1.8 V from the TPS7A02; the sensor rail MAG_PWR is the BQ25155 LDO output (on by default, 1.8 V); battery voltage is read from the BQ25155, not a divider; add checks for charge current (10 mA default), sleep current against the 577 nA budget, and status LEDs fully dark when off.

Targets marked *provisional* are starting points to be revised after the first measurements.
Record every result in `docs/test-log.md` (date, board serial, firmware commit, numbers).

## Stage 0 - before power (bare and assembled boards)

| # | Check | Pass |
|---|---|---|
| 0.1 | Bare-board continuity: 3V3, VBAT, VBUS each to GND | No shorts |
| 0.2 | MLX90393 footprint and pinout against the datasheet | Matches `hardware/lib/ProbeLib.kicad_sym` |
| 0.3 | Fit check on probe v218: hole positions, tab clears bottom cap, USB plug clears the frame | Boards seat flat on all standoffs |
| 0.4 | Piston travel: push stylus through the full 2 mm | Nothing on either inner face touches the piston, magnet or spring |
| 0.5 | Link wires: 8 straight wires, X = -6.6 mm column | Clear of spring through full travel |

## Stage 1 - power (board B alone, bench supply in place of the cell)

| # | Check | Pass |
|---|---|---|
| 1.1 | 3.7 V on battery pads: 3V3 rail | 3.25 - 3.35 V |
| 1.2 | Quiescent current, nothing connected to the link | under 10 uA *provisional* |
| 1.3 | USB 5 V in: charge current into a 3.7 V source | 19 - 23 mA; orange LED on |
| 1.4 | Charge termination at 4.2 V | LED off, voltage holds 4.16 - 4.24 V |
| 1.5 | Over-discharge: ramp supply down | Protection opens at about 2.4 V, recovers on charge |
| 1.6 | Short 3V3 briefly through 1 ohm | Protection or regulator limits; recovers |
| 1.7 | NPN output: drive TRIG_OUT high with a 10k pull-up to 5 V on J3 | Output pulls below 0.3 V |

## Stage 2 - bring-up (both boards linked, no mechanism)

| # | Check | Pass |
|---|---|---|
| 2.1 | USB enumerates in DFU mode with BOOT0 pad held high | Device listed by the host |
| 2.2 | Flash a blink test | Red and green LEDs on A, green LED on B all controllable |
| 2.3 | SPI: read MLX90393 status from both sensors, LIS2DH12 WHO_AM_I | Correct IDs |
| 2.4 | Shared TRIG starts both conversions; both DRDY lines fire | Both within 50 us of each other *provisional* |
| 2.5 | IR LEDs pulse on both boards (phone camera or IR receiver) | Visible on both faces |
| 2.6 | VBAT_SENSE reading against a multimeter | Within 2 % |
| 2.7 | Accelerometer wake from stop mode on a tap | Wakes; sleep current under 15 uA *provisional* |
| 2.8 | Zero button read | Clean edge, no stuck state |

## Stage 3 - sensing on the bench (boards on the probe, probe in a vee block)

Use a micrometer head or gauge blocks to move the stylus by known amounts.

| # | Measurement | Record |
|---|---|---|
| 3.1 | Noise floor of (A - B) / (A + B) at each sensor speed setting, stylus free | RMS in counts and equivalent tip motion |
| 3.2 | Sensitivity: differential signal against tip displacement, 0 - 50 um in 5 um steps, four directions | Counts per um, per direction |
| 3.3 | Linearity and saturation through the full 2 mm travel | Where each sensor saturates; over-travel alarm point |
| 3.4 | Reseat error: deflect 0.5 mm and release, 50 times | Spread of the rest reading |
| 3.5 | Stray field rejection: bring a magnet or a running motor to 50 mm | Change in differential against change in each raw sensor |
| 3.6 | Temperature: warm the body 10 K with a heat gun | Drift of the rest reading with and without ratio compensation |

Decide the trigger threshold from 3.1 and 3.4: at least 6 x noise RMS and above the reseat spread.

## Stage 4 - on the machine (wired NPN output into the controller probe input)

| # | Test | Target (*provisional*) |
|---|---|---|
| 4.1 | Unidirectional repeatability: 50 touches on a gauge block, one direction, 50 mm/min | 2 sigma under 3 um |
| 4.2 | Repeat 4.1 in +X, -X, +Y, -Y, -Z | Each under 3 um |
| 4.3 | Lobing: touch a ring gauge every 15 deg | Pre-travel variation under 10 um before calibration |
| 4.4 | Speed dependence: 10, 50, 100, 300 mm/min | Trigger point shift per mm/min; pick probing speed |
| 4.5 | Spindle orientation: repeat 4.1 at four spindle angles | Stylus run-out separated from probe error |
| 4.6 | Tool change: remove and reload the probe 10 times, re-measure a datum | Reload repeatability |
| 4.7 | Interference: repeat 4.1 with servos enabled, coolant pump on, spindle neighbour running | No false triggers in 10 minutes idle |
| 4.8 | Over-travel alarm: jog 1.5 mm past contact slowly | Alarm asserted before 2 mm |
| 4.9 | Crash recovery: after 4.8, repeat 4.1 | Returns to within 4.1 spread |

## Stage 5 - battery and wireless

| # | Test | Record |
|---|---|---|
| 5.1 | Awake current while probing, and average over a 10-minute probing routine | mA; projected touches per charge |
| 5.2 | Sleep current in the tool magazine with machine running (vibration) | False wake count per hour |
| 5.3 | Full charge time from protection cut-off | Minutes |
| 5.4 | IR link: trigger latency and jitter against the wired output | us; over 360 deg of spindle angle and across the work envelope |
| 5.5 | IR link in coolant mist and under shop lighting | Missed-trigger count |

## Exit criteria for the test-bed revision

- Stages 0 - 2 all pass.
- Stage 3 gives a threshold that sits above noise and reseat spread with margin.
- Stage 4.1 - 4.2 meet target, or the limiting factor (sensor noise, seat, guidance) is identified with data.
