# CAD

- `lemonzest_probe_mule_v201_rev041.step` and `.f3d` - the whole probe (`probe mule v201`, shopkeeper's mechanics) with
  board A rev 0.4.1 placed. Shopkeeper agreed to it being public (2026-12-02): "its somewhat fixed for the test mule".
  It is his design; no license has been chosen for this repo yet. The STEP holds what was visible; the Fusion
  archive also holds hidden bodies and board B.

- `probe_sensor_A_detailed.step`, `probe_power_B_detailed.step` - the rev 0.4.1 boards with black solder mask, pads, legend and the gold wordmark as geometry (larger files; use these for renders).
- `probe_sensor_A.step`, `probe_power_B.step` - plain board models exported from KiCad, origin at the probe axis (board X = probe X, board Y = probe Z).
- The probe mechanism itself (`probe mule v201`; rev 0.3 and earlier were drawn to `probe v218`) is shopkeeper's design and is shared in the miniMonster automation Discord, channel `#lemonzest-probing-and-tool-setting`. It is in this folder (see above).

## Placing the boards in the probe model

Import each STEP into the probe assembly, then apply (STEP coordinates u, v, w in mm; w is through the board thickness):

| Board | Fusion X | Fusion Y | Fusion Z |
|---|---|---|---|
| A (front) | u | -7.4 - w | v |
| B (back) | -u | 7.4 + w | v |

The inner face of each board lands on the standoff faces at Y = -7.4 mm and Y = +7.4 mm.
The two magnetometers land on the placeholder chips at Z = 29.0 and 34.6 mm.

Both boards are 0.8 mm thick. In `probe mule v201` board A lands on its three standoffs. Board B lands where the
printed battery shell is and overlaps it, so it is hidden in the placed copy.

Notes on the models: the link and output holes appear as pin headers (they are bare wire holes). The magnetometer
and small-FET bodies are scaled stand-ins. The battery leads are not modelled; they solder into J4 on board A
(square pad B-, round pad B+).

## The placed copy

The rev 0.4.1 boards are placed in a copy of `probe mule v201` as the detailed models (black mask, copper and
legend as geometry). Board B is hidden there because it overlaps the printed battery shell.

![Board A on the probe](../docs/images/fusion_assembly_rev041.png)
