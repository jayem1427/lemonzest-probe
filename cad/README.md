# CAD

- `probe_sensor_A_detailed.step`, `probe_power_B_detailed.step` - the rev 0.4.1 boards with black solder mask, pads, legend and the gold wordmark as geometry (larger files; use these for renders).
- `probe_sensor_A.step`, `probe_power_B.step` - plain board models exported from KiCad, origin at the probe axis (board X = probe X, board Y = probe Z).
- The probe mechanism itself (`probe mule v201`; rev 0.3 and earlier were drawn to `probe v218`) is shopkeeper's design and is shared in the miniMonster automation Discord, channel `#lemonzest-probing-and-tool-setting`. It is not redistributed here.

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

## Making the Fusion model look like the KiCad render

A STEP import shows a flat black board: the solder mask becomes an opaque slab and the tracks disappear under it.
Two things fix that, and both are applied in `probe v218`:

The copy of `probe v218` on file still holds the rev 0.2 boards with decals. The rev 0.4.1 boards are placed in a copy of
`probe mule v201` as the detailed models (black mask, copper and legend as geometry, no decals needed); the
picture below is that copy. Board B is hidden there because it overlaps the printed battery shell.

- **Decals.** `hardware/mockup/decal/*.png` are board-only KiCad renders cropped exactly to each board outline
  (`hardware/tools/decal_img.py`). Each is applied as a decal on the matching face of the bare-board body, sized
  to the board (23.5 x 21.04 mm for A, 23.5 x 17.79 mm for B; mirror the image on the inner face, and turn off
  "chain faces" or it wraps round the edges). The copper, pad, via, legend and mask bodies are then hidden so the
  decal shows; the 3D components stay.
- **Materials**, for when the decals are off: gold on the pads and wordmark, dark bronze on the tracks, mask
  hidden, black board core.

![Board A on the probe](../docs/images/fusion_assembly_rev041.png)
