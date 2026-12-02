# Setup and use - rev 0.4.1

Everything here is the intended procedure for an **unbuilt, untested** design. On the first unit follow
[test-plan.md](test-plan.md) instead of trusting these steps.

## 1. Assemble

1. **Board A** arrives assembled from the fab (`hardware/panel/jlcpcb/`). It is the whole probe.
2. **Flash the firmware** while the inner face is still reachable: [flashing.md](flashing.md). The programming
   pads are on the inner face.
3. **Solder the cell** to J4 on board A: square pad = B-, round pad = B+ (both marked). Reversing it will damage
   the charger.
4. **Wake the charger.** The BQ25155 starts in ship mode when a cell is first connected. Plug in USB-C once, or
   short Tag-Connect pad 6 to ground for a moment.
5. **Board B (optional)** joins on four wires between J2 on board A and J1 on board B: 1 PMID, 2 IR_K,
   3 TRIG_OUT, 4 GND. It does not fit beside the printed battery shell: see
   [board-b-decision.md](board-b-decision.md).

## 2. Mount on the probe

1. Board A goes on the three front standoffs with the two sensors facing the magnet and the tab pointing down.
2. Push the stylus through its travel by hand and check that nothing touches the piston, the magnet or the
   cell wires.

## 3. Wired output (for tests before a receiver exists)

- **With board B:** J3 on board B is an open-drain output and ground. It pulls to ground while the probe is
  touching. The controller input needs its own pull-up (5 to 24 V); most probe inputs have one.
- **Without board B:** the trigger signal is on J2 hole 3 of board A. It is 1.8 V logic, high while touching,
  and must not be wired to a machine input directly. Use a transistor or an optocoupler.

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
