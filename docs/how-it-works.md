# How the probe works

![Mechanism animation](images/mechanism.gif)

The animation is drawn from a section through `probe mule v201` (shopkeeper's mechanics) and the field model in
[`sim/magnet.py`](../sim/magnet.py). The motion is exaggerated so it can be seen. Nothing here is measured.

## Mechanism (probe mule v201)

1. **Seat.** The stylus screws into a carrier. The carrier rests in a ring seat in the bottom cap.
2. **Preload.** A spring pushes a piston down on the carrier and holds it in the seat.
3. **Deflection.** Pushing the stylus sideways tips the carrier about the far side of its seat, and the near side
   lifts the piston. Pushing the stylus up lifts the whole carrier. Either way the piston rises.
4. **Sensing.** The piston carries a 3 x 1.5 mm magnet, magnetised toward board A. Two MLX90394 magnetometers sit
   on the inner face of board A, 5.6 mm apart, one above and one below the magnet. As the magnet rises it moves
   toward sensor A and away from sensor B.
5. **Trigger.** The firmware subtracts the two sensors and watches how far that difference has moved from its
   rest value. Past a threshold it is a touch; past a much larger level it is an over-travel alarm.

An earlier version of this page described `probe v218` and a seat with Hirth teeth. The seat detail of v201 was
read from one section of the model and is not confirmed with shopkeeper.

## Numbers that matter

| Quantity | Value | Source |
|---|---|---|
| Seat to ball centre | 22.5 mm | section of the model |
| Seat contact radius / piston contact radius | about 4.2 mm / 5.5 mm | section of the model (my reading) |
| Magnet lift per 1 um sideways at the tip | about 0.43 um | (4.2 + 5.5) / 22.5 |
| Magnet lift per 1 um push from below | 1 um | whole carrier lifts |
| Sensor spacing | 5.6 mm | board A |
| Magnet face to sensor package | 1.0 mm | model with board A rev 0.4.1 placed |
| Signal per um of magnet lift | about 24 counts (36 uT) | `sim/magnet.py` |
| Tip travel to trigger at the default threshold | about 6 um sideways, 2.5 um from below | `sim/magnet.py` |

The earlier figure of 0.25 um per um assumed the piston is pushed at its centre. In the v201 section the piston
rests on the carrier's rim, which gives 0.43. Which one is right depends on where they really touch.

## Why two sensors

- A uniform stray field (spindle motor, servo, nearby steel) adds equally to both sensors and cancels in the
  difference. The model confirms this for a uniform field; a field with a gradient does not cancel fully.
- Each sensor has its own I2C bus, so the two are started and read at the same moment.

## What will probably limit accuracy

- **Seat friction.** The carrier has to slide back to the same place every time. Finish, hardness and
  lubrication of the seat set the repeatability. A resin print will not represent this.
- **Piston guidance.** If the piston moves sideways as well as up, the reading depends on direction. The model
  says 0.05 mm of sideways magnet movement reads as 26 counts, which is 40 % of the trigger threshold.
- **Sensor noise against speed.** The probe can only trigger when a sample arrives. With the fastest filter a
  sample takes about 1.7 ms, which is 2.9 um of travel at 100 mm/min, or about 1 um of spread
  ([simulation.md](simulation.md)). Probing slower tightens it. Dan Mills's suggestion of an analog Hall sensor with a comparator addresses this.
- **Sensor range.** The sensors sit at about 77 % of their typical range at rest (87 % of the minimum) and pass it after about 0.4 mm of
  magnet lift (see [simulation.md](simulation.md)).
- **Magnetic parts nearby.** Steel parts near the magnet shift the field. The effect is a fixed offset, but it
  uses up sensor range.

Expected outcome: it should trigger reliably; repeatability of a few microns is realistic for a first build,
sub-micron is not assured.
