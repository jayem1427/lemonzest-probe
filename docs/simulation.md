# Simulation: what was computed, and what it is worth

Nothing has been built. These are the checks that can be run on a computer today. Each one says what it
assumes, because a simulation only tests the model it was given.

| Simulation | Where | Result |
|---|---|---|
| Magnet field at the two sensors | [`sim/magnet.py`](../sim/magnet.py) | Triggers after about 6 um of sideways tip travel. **Sensors leave their range after about 0.4 mm of magnet lift.** |
| Supply during the IR codes | [`sim/ir_supply.py`](../sim/ir_supply.py) | Supply stays above 3.05 V in every case tried; the charger cuts off at 3.0 V. |
| Sensor noise against speed | [`sim/trigger_noise.py`](../sim/trigger_noise.py) | The chip's default filter is too slow. Firmware 0.4.1 uses the fastest one. |
| Firmware on an emulated MCU | [`firmware/rev0.4-mspm0/tools/sim.py`](../firmware/rev0.4-mspm0/README.md) | 18 checks pass (see the firmware README). |
| Design rules on the netlist and boards | [`hardware/tools/checks.py`](logic-checks.md) | 0 fail, 13 warnings. |

## 1. Magnet and sensors

```
python sim/magnet.py --plot docs/images/sim_magnet.png
```

![Magnet simulation](images/sim_magnet.png)

The magnet is summed as a grid of small dipoles and the field is taken at each sensor. The trigger number is
computed the same way the firmware computes it.

| Result | Value |
|---|---|
| Field at each sensor at rest | about 38 mT along the probe axis. The range is +/-49.1 mT typical, +/-43.6 mT minimum |
| Signal near rest | 24 counts (36 uT) per um of magnet lift |
| Trigger at the default threshold (60 counts) | 2.5 um of lift: about 6 um sideways at the tip, 2.5 um from below |
| Over-travel alarm (6000 counts) | 0.24 mm of lift: about 0.56 mm sideways at the tip |
| Field passes 50 mT | from 0.38 mm of lift (0.22 to 0.65 mm with the gap 0.2 mm smaller or larger) |
| Field at the full 2 mm of travel | about 124 mT |
| Uniform stray field on both sensors | no change in the trigger number |
| Magnet 0.05 mm sideways, no lift | 26 counts |

What this means:

- **The trigger itself has margin.** A few microns of travel gives a signal well above one count.
- **The sensors are driven past their range during over-travel.** The alarm level is reached first (0.24 mm
  against 0.38 mm), but the margin is small and depends on the gap. The datasheet says data past full scale is "not correct" and
  sets a flag per axis. Firmware 0.4.1 reads the flags and holds a flagged axis at full scale, so an over-travel
  keeps reading as large. That path has not been exercised, in simulation or on a chip.
- **The rest field uses 77 % of the typical range and 87 % of the minimum.** The model is good to about 20 %,
  so a part at the low end of the range could be at its limit at rest. Shopkeeper says the magnet is sized for
  the sensor; this is the first thing to measure on a real board (test 3.1).

Assumptions: N35 at 1.19 T; the sensing element is at mid-height of the package (0.2 mm matters, see the table);
no steel anywhere; the lever figures in [how-it-works.md](how-it-works.md). Expect the field values to be right
within about 20 %, not better. Sensor noise is not modelled, so this does not say whether a 60 count threshold
is usable; section 3 does that.

## 2. Supply during the IR codes

```
python sim/ir_supply.py --plot docs/images/sim_ir_supply.png
```

![IR supply simulation](images/sim_ir_supply.png)

The logic checks warn that the supply could drop 0.73 V in a 100 us pulse if the cell supplied nothing. This
simulation runs the pattern the firmware really sends (the alarm code: four bursts of 23 carrier cycles, 8 us on
and 17 us off) with the cell connected.

| Case | Lowest supply |
|---|---|
| Board A alone (4 LEDs), 3.7 V cell, cell resistance 0.5 to 3 ohm | 3.41 to 3.63 V |
| Board A alone, cell at the 3.4 V low-battery level | 3.15 to 3.34 V |
| With board B (6 LEDs), 3.4 V cell, 3 ohm, capacitors at 40 % of nominal | 3.05 V (worst case tried) |

What this means:

- The regulator for the MCU needs about 2 V, so the MCU supply is not at risk in any case tried.
- The BQ25155 disconnects the cell below 3.0 V by default (datasheet; no delay is given). Board A alone on a
  3.4 V cell dips to 3.16 V in the worst case tried, so there is margin, but not much. The firmware could lower
  the cut-off to 2.8 V.
- The firmware should not read the battery voltage during or just after an IR code, or it will report a low
  battery early.
- The LEDs get about 70 mA each, not 80, because the supply sags and the current falls with it.

Assumptions: cell resistance 0.5 to 3 ohm (not known for the LIR1040; measure it); 0.135 ohm for the charger's
switch (datasheet maximum); LED drop 1.35 V; capacitors at 100 % and at 40 % of nominal.

## 3. Sensor noise against speed

```
python sim/trigger_noise.py 100
```

The datasheet gives the noise and the conversion time for each filter setting. A quieter filter is slower, and
the probe can only trigger when a sample arrives, so a slow filter spreads the trigger point. At 100 mm/min,
sideways touch, threshold 60 counts:

| Filter | Noise of A - B, per axis | Time per sample | Lowest safe threshold | Tip travel per sample | Spread of the trigger point (1 sigma) |
|---|---|---|---|---|---|
| 0 (firmware 0.4.1) | 9.2 uT | 1.7 ms | 42 counts | 2.9 um | 1.0 um |
| 1 | 6.5 uT | 2.1 ms | 30 counts | 3.4 um | 1.1 um |
| 4 (chip default, X and Y) | 2.3 uT | 6.5 ms | 11 counts | 10.9 um | 3.2 um |
| 7 | 0.8 uT | 42.5 ms | 4 counts | 70.8 um | 20 um |

"Lowest safe threshold" allows less than one false trigger in 1000 hours from sensor noise alone.

What this means:

- Firmware 0.4.0 left the filter at the chip default, which costs about 3 um of spread at 100 mm/min. Firmware
  0.4.1 sets the fastest filter. The 60 count threshold is still above the noise there.
- About 1 ms of each sample is the software I2C traffic, which is now the larger part. Reading one axis
  instead of three, or a faster bus, is the next gain.
- Spread scales with feed: probe slower for a tighter result.

Assumptions: typical datasheet noise at room temperature, white and Gaussian; all three axes at the same
filter; 1 ms of bus time per sample (not measured); no vibration, no seat friction. Real noise on the machine
will be worse than this, so treat the table as the best case.

## What simulation cannot give, and what would

| Risk | Why simulation does not cover it | What would |
|---|---|---|
| Wrong footprint or pinout | The model and the board come from the same library | Print the board 1:1 and lay the parts on it; second person reads the datasheets |
| Register use in firmware | The chip models were written from the same reading of the datasheets | Run the firmware on evaluation boards (below) |
| Noise on the machine (vibration, motors) | Only the chip's own noise is modelled | One MLX90394 breakout and a magnet on a micrometer stage, then the real probe |
| Seat repeatability | Friction is not predictable | The built mechanism |
| IR range and coverage | Depends on the receiver and the machine | LEDs on a bench with the receiver module |
| Charger behaviour (ship mode, defaults, undervoltage) | No vendor model was used | BQ25155 evaluation module |

**The step that buys the most confidence before fabricating boards** is a bench set of evaluation boards wired
together and running this firmware: a TI LaunchPad for the MSPM0G3519 (or G3507), a BQ25155 evaluation module, a
LIS2DW12 breakout and two MLX90394 breakouts. It tests the register use, the pin functions and the sensor noise,
which are the three things no simulation here can. Part numbers and prices were not looked up.

A circuit simulator (KiCad ships ngspice) would add little here: the analog part is a capacitor, a cell and
LEDs with resistors, which the script above already covers, and there are no vendor models in the project for
the charger or the regulator.
