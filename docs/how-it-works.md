# How the probe works

## Mechanism (probe v218)

1. **Seat.** The stylus carrier has a ring of Hirth teeth on its underside. It sits in a matching toothed ring in the bottom cap. Many teeth share the load, so the seat repeats by averaging rather than by three exact contact points.
2. **Preload.** A spring pushes a keyed piston down on the carrier and holds it in the teeth.
3. **Deflection.** Pushing the stylus sideways tips the carrier about the teeth on the far side. Pushing it up lifts the whole carrier. Either way the piston rises.
4. **Sensing.** The piston carries a 3 x 1.5 mm N35 magnet, magnetised toward board A. Two MLX90394 magnetometers sit on the inner face of board A, 5.6 mm apart, one above and one below the magnet, about 0.6 mm from its face. As the magnet rises, one sensor's field grows and the other's shrinks.
5. **Trigger.** Firmware compares the two sensors. A change in the difference beyond a threshold is a touch. The third axis sees the magnet approaching the end of its 2 mm travel and raises an over-travel alarm.

## Numbers that matter

| Quantity | Value | Source |
|---|---|---|
| Stylus length, tooth plane to ball | about 22 mm | measured in the model |
| Tooth ring radius | about 5 mm | measured in the model |
| Magnet travel per 1 um at the tip | about 0.25 um | 5 / 22 lever ratio; matches the figure quoted in the channel |
| Sensor spacing | 5.6 mm | placeholder chips in the model |
| Magnet-to-sensor face gap | about 0.6 mm | model |
| MLX90394 start-up from power-down | 0.15 ms typical, 0.4 ms max per axis | Melexis datasheet rev 004 |
| MLX90394 range | +/-5 mT or +/-50 mT | Melexis datasheet rev 004 |

## Why two sensors

- A uniform stray field (spindle motor, servo, nearby steel) adds equally to both sensors and cancels in the difference.
- Magnet strength falls about 0.1 % per kelvin. Using (A - B) / (A + B) cancels that too.
- Each sensor has its own I2C bus (rev 0.2), so the two can be started and read at the same time and the subtraction is of near-simultaneous samples.

## What will probably limit accuracy

- **Sensor noise against speed.** The fastest sensor mode is also its noisiest. Resolving 250 nm of magnet motion will likely need slower, filtered sampling, which adds latency. At 100 mm/min, 1 ms of latency jitter is 1.7 um. Dan Mills's suggestion of an analog Hall sensor with a comparator addresses exactly this.
- **Seat friction.** A lightly preloaded Hirth seat depends on the teeth sliding back to the same place. Tooth finish, hardness and lubrication set the repeatability. A resin print will not represent this.
- **Piston guidance.** If the tilted carrier pushes the piston off-centre, the magnet moves sideways as well as up, which shows up as direction-dependent trigger points.
- **Magnetic parts nearby.** Hardened tooth parts are usually magnetic steel and sit about 3 mm from the magnet. The effect is a fixed offset and should calibrate out, but it reduces the usable sensor range.

Expected outcome: it should trigger reliably; repeatability of a few microns is realistic for a first build, sub-micron is not assured.
