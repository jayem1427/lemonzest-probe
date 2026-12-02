# Setup and use - rev 0.5

Everything here is the intended procedure for an **unbuilt, untested** design. On the first unit follow
[test-plan.md](test-plan.md) instead of trusting these steps.

## 1. Assemble

1. **The board** arrives assembled from the fab (`hardware/panel/jlcpcb/`). It is the whole probe.
2. **Flash the firmware** while the inner face is still reachable: [flashing.md](flashing.md). The programming
   pads are on the inner face.
3. **Solder the cell** to J4: square pad = B-, round pad = B+ (both marked). Reversing it will damage
   the charger.
4. **Wake the charger.** The BQ25155 starts in ship mode when a cell is first connected. Plug in USB-C once, or
   short Tag-Connect pad 6 to ground for a moment.
## 2. Mount on the probe

1. The board goes on the three front standoffs with the two sensors facing the magnet and the tab pointing down.
2. Push the stylus through its travel by hand and check that nothing touches the piston, the magnet or the
   cell wires.

## 3. Wired output (for tests before a receiver exists)

J2 is four bare holes at the top left of the front face (hole 1 is the square one):

| Hole | Signal | Use |
|---|---|---|
| 1 | PMID | supply, 3.0 to 4.5 V. Not needed for the output |
| 2 | Open-drain output | pulls to ground while the probe is touching. Rated 30 V |
| 3 | TRIG_OUT | 1.8 V logic, high while touching. For a scope or logic analyser only |
| 4 | GND | |

Wire holes 2 and 4 to the controller's probe input and its ground. The input needs its own pull-up (5 to 24 V);
most probe inputs have one. Do not wire hole 3 to a machine input.

Test by hand and watch the controller's input indicator before running any probing cycle.

## 4. Lights and button

| What you see | Meaning |
|---|---|
| White, 1 blink at start-up | All chips answered |
| White, 2 / 3 / 4 blinks at start-up | Charger / accelerometer / magnetometers did not answer |
| Blue on | Touching |

| Button | Action |
|---|---|
| Short press | Take the current rest position as zero. Keep the stylus free |
| Hold 2 s | Sleep now |

## 5. Day-to-day

- **Wake:** move the probe. The accelerometer wakes it; the button cannot. It restarts and takes a new zero, so
  keep the stylus clear of the part for the first second.
- **Sleep:** after 2 minutes with no touch, button press or motion.
- **Charge:** USB-C on board A. The charger's default is 10 mA, so a 36 mAh cell takes about 4 hours. There is
  no charge light.
- **Low battery:** below 3.4 V the probe sends the battery-low IR code. There is no light for it.

## Limits of this revision

- **No settings without rebuilding.** Threshold and timing are constants in `firmware/rev0.4-mspm0/src/config.h`.
  There is no serial console; reading raw sensor values needs a debugger on the SWD pads.
- **No receiver exists.** The IR codes are a placeholder: see [../receiver/README.md](../receiver/README.md).
- Over-travel is reported by IR code only; the wired output simply stays on.
- Thresholds are in raw sensor counts, not microns.
