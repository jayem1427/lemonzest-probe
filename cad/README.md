# CAD

- `lemonzest_probe_mule_v201_rev05.step` and `.f3d` - the whole probe (`probe mule v201`, shopkeeper's mechanics)
  with the rev 0.5 board placed. Shopkeeper agreed to it being public (2026-12-02): "its somewhat fixed for the
  test mule". It is his design; no license has been chosen for this repo yet. The STEP holds what was visible;
  the Fusion archive also holds hidden bodies.
- `probe_sensor_A_detailed.step` - the rev 0.5 board with black solder mask, pads, legend and the gold wordmark
  as geometry (a large file; use it for renders).
- `probe_sensor_A.step` - the plain board model exported from KiCad, origin at the probe axis (board X = probe X,
  board Y = probe Z).

The mechanism is shared in the miniMonster automation Discord, channel `#lemonzest-probing-and-tool-setting`.

## Placing the board in the probe model

Import the STEP into the probe assembly, then apply (STEP coordinates u, v, w in mm; w is through the board
thickness): Fusion X = u, Fusion Y = -7.4 - w, Fusion Z = v.

The inner face lands on the three standoff faces at Y = -7.4 mm, and the two magnetometers land on the
placeholder chips at Z = 29.0 and 34.6 mm. The board is 0.8 mm thick.

Notes on the models: the magnetometer and small-FET bodies are scaled stand-ins. The battery leads are not
modelled; they solder into J4 (square pad B-, round pad B+). J2 is four bare holes.

## The placed copy

![The board on the probe](../docs/images/fusion_front_rev05.png)

Checked for collisions against every visible body of the model: none. One ground track on the inner face lies
under the lower-left standoff, which the design rule allows.
