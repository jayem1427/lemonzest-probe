# Test plan - rev 0.5

Targets marked *provisional* are starting points. "Predicted" values come from [simulation.md](simulation.md)
and are there to be proved wrong. Record every result in `docs/test-log.md` (date, board, firmware commit,
numbers).

## Stage 0 - before power

| # | Check | Pass |
|---|---|---|
| 0.1 | Bare board: VBUS, BAT, PMID, VDD, MAG_PWR each to GND | No shorts |
| 0.2 | Footprints against the parts: MLX90394, BQ25155, MSPM0G3519, TPS7A02, LIS2DW12 | Every item under "Must check" in [pre-order-checklist.md](pre-order-checklist.md) |
| 0.3 | Fit on `probe mule v201`: holes, tab, USB plug, screw heads | Board seats flat on three standoffs; nothing under a screw head |
| 0.4 | Push the stylus through its full travel | Nothing on the inner face touches the piston, magnet or spring |

## Stage 1 - power (bench supply through 1 ohm in place of the cell, limited to 50 mA)

| # | Check | Pass |
|---|---|---|
| 1.1 | 3.7 V on J4, then plug USB once | Charger leaves ship mode; VDD 1.75 - 1.85 V |
| 1.2 | MAG_PWR with no firmware | 1.8 V (the charger's default) |
| 1.3 | Charge current into a 3.7 V source on USB | About 10 mA |
| 1.4 | Charge termination | Holds 4.16 - 4.24 V |
| 1.5 | Status LEDs with pins left open, on battery and on USB | Dark; note any glow on USB (expected by the logic checks) |

## Stage 2 - bring-up (no mechanism)

| # | Check | Pass |
|---|---|---|
| 2.1 | SWD connects through the Tag-Connect pads | MCU identified |
| 2.2 | Flash firmware 0.4.1 | White LED blinks once at start-up |
| 2.3 | If it blinks 2, 3 or 4 times | Charger, accelerometer or magnetometers are silent: stop and find out why |
| 2.4 | Button: short press, 2 s hold | New zero; sleeps |
| 2.5 | Motion wake | Wakes on a tap; does not wake on the button |
| 2.6 | Sleep current at the cell | Under 700 nA (budget 577 nA) |
| 2.7 | IR LEDs during a code (phone camera) | All four light: two on the front, two on the back |
| 2.10 | J2 hole 2 through 10k to 5 V, press the stylus | Low while touching, 5 V otherwise |
| 2.8 | Scope PMID during the alarm code | Predicted: stays above 3.4 V on a healthy cell. Record the lowest value |
| 2.9 | Battery reading against a multimeter | Within 2 % |

## Stage 3 - sensing on the bench (board on the probe, probe in a vee block)

Raw sensor values need a debugger on the SWD pads; the firmware has no console. Use a micrometer head or gauge
blocks to move the stylus by known amounts.

| # | Measurement | Record |
|---|---|---|
| 3.1 | Field at each sensor at rest | Predicted: about 38 mT on the axis along the probe, of a 50 mT range |
| 3.2 | Noise of the trigger number, stylus free | RMS in counts. This decides whether the 60 count threshold stands |
| 3.3 | Trigger number against tip displacement, 0 - 50 um in 5 um steps, four directions and from below | Predicted: about 10 counts per um sideways, 24 per um from below |
| 3.4 | Through the full travel: where each sensor reaches full scale, and what it reports beyond | Predicted: full scale after about 0.4 mm of magnet lift. **Check the reading does not wrap** |
| 3.5 | Over-travel alarm point | Predicted: about 0.56 mm sideways at the tip |
| 3.6 | Reseat error: deflect 0.5 mm and release, 50 times | Spread of the rest reading |
| 3.7 | Stray field: bring a magnet or a running motor to 50 mm | Change in the difference against change in each sensor |
| 3.8 | Temperature: warm the body 10 K | Drift of the rest reading |

Set the threshold from 3.2 and 3.6: at least 6 x noise RMS and above the reseat spread.

## Stage 4 - on the machine (wired output, see [setup-and-use.md](setup-and-use.md))

| # | Test | Target (*provisional*) |
|---|---|---|
| 4.1 | 50 touches on a gauge block, one direction, 50 mm/min | 2 sigma under 3 um |
| 4.2 | Repeat 4.1 in +X, -X, +Y, -Y, -Z | Each under 3 um |
| 4.3 | Touch a ring gauge every 15 deg | Pre-travel variation under 10 um before calibration |
| 4.4 | Speed: 10, 50, 100, 300 mm/min | Trigger point shift per mm/min |
| 4.5 | Remove and reload the probe 10 times | Reload repeatability |
| 4.6 | Servos on, coolant pump on, spindle neighbour running, 10 minutes idle | No false triggers |
| 4.7 | Jog slowly past contact until the alarm | Alarm before the sensors leave their range |
| 4.8 | After 4.7, repeat 4.1 | Returns to within the 4.1 spread |

## Stage 5 - battery and IR

| # | Test | Record |
|---|---|---|
| 5.1 | Awake current, and average over a 10-minute probing routine | mA; touches per charge |
| 5.2 | False wakes in the tool magazine with the machine running | Count per hour |
| 5.3 | Cell internal resistance (voltage step under a known load) | Ohms; compare with the 0.5 - 3 ohm assumed |
| 5.4 | IR to the receiver: delay and spread against the wired output | us; at every spindle angle and across the work envelope |
| 5.5 | IR in coolant mist and under shop lighting | Missed codes |

## Exit criteria

- Stages 0 - 2 all pass.
- Stage 3 gives a threshold that sits above noise and reseat spread with margin, and the sensors behave
  predictably past full scale.
- Stage 4.1 - 4.2 meet target, or the limiting factor (sensor noise, seat, guidance) is identified with data.
