# CAD

- `probe_sensor_A_detailed.step`, `probe_power_B_detailed.step` - the same boards with black solder mask, pads, legend and the gold wordmark as geometry (larger files; use these for renders).
- `probe_sensor_A.step`, `probe_power_B.step` - board models exported from KiCad, origin at the probe axis (board X = probe X, board Y = probe Z).
- The probe mechanism itself (`probe v218`) is shopkeeper's design and is shared in the miniMonster automation Discord, channel `#lemonzest-probing-and-tool-setting`. It is not redistributed here.

## Placing the boards in the probe model

Import each STEP into the probe assembly, then apply (STEP coordinates u, v, w in mm; w is through the board thickness):

| Board | Fusion X | Fusion Y | Fusion Z |
|---|---|---|---|
| A (front) | u | -7.4 - w | v |
| B (back) | -u | 7.4 + w | v |

The inner face of each board lands on the standoff faces at Y = -7.4 mm and Y = +7.4 mm.
The two magnetometers land on the placeholder chips at Z = 29.0 and 34.6 mm.

Notes on the models: the link and output holes appear as pin headers (they are bare wire holes). The battery leads are not modelled; they solder into J2 on board B (marked B+ / B-).

![Board A with USB-C](../docs/images/fusion_board_A_usb.png)

![Board A on the probe](../docs/images/fusion_board_A_front.png)
