# LemonZest touch probe - electronics

Test-bed electronics for the LemonZest wireless touch probe being designed in the miniMonster automation
Discord (`#lemonzest-probing-and-tool-setting`). The probe mechanics are shopkeeper's design (`probe v218`);
this repo holds the two circuit boards that bolt onto it, their documentation, and the plan for proving them out.

**Status: rev 0.2, untested design.** Nothing here has been built or powered, and there is no firmware for this
revision yet. Read [docs/pre-order-checklist.md](docs/pre-order-checklist.md) before ordering boards.

Rev 0.2 is a redesign after a review by k1 and shopkeeper on 2026-11-30.
[docs/feedback-review.md](docs/feedback-review.md) scores the first attempt against every point they raised.
Rev 0.1 is kept at the git tag `rev0.1`.

| Front (board A) | Back (board B) |
|---|---|
| ![Assembly, front](docs/images/fusion_assembly_rev02.png) | ![Assembly, back](docs/images/fusion_assembly_back_rev02.png) |

## What changed in rev 0.2

| | Rev 0.1 | Rev 0.2 |
|---|---|---|
| MCU | STM32L412, USB bootloader | TI MSPM0G3519 (MSPM0G3507 fits too), programmed over SWD |
| Magnetometers | 2x MLX90393 (SPI) | 2x MLX90394 (I2C), supply switched by the MCU |
| Accelerometer | LIS2DH12 | LIS2DW12 |
| Supply | 3.3 V linear regulator | 1.8 V switching regulator, 60 nA quiescent |
| Layers | 4 (board A), 2 (board B) | 6 on both, two solid ground layers |
| Small transistors | SOT-23 | 1.0 x 0.6 mm leadless FETs; no SOT packages left |
| Debug | loose test pads | Tag-Connect TC2030-NL pads |
| USB-C | charge + data | charge only |
| Panel | one probe | two probes |

## What is here

| Path | Contents |
|---|---|
| `hardware/probe_sensor_A/` | KiCad 10 project - sensor board (front). |
| `hardware/probe_power_B/` | KiCad 10 project - power board (back). |
| `hardware/lib/` | Project symbols and footprints (MLX90394, MSPM0, TPS62840, FemtoFET, ...). |
| `hardware/docs/<board>/` | Generated outputs: schematic PDF, face drawings, renders, BOM, STEP, `fab/` Gerbers + drill + pick-and-place. |
| `hardware/panel/` | Two probes (2x board A, 2x board B) in one 66 x 61 mm panel, with JLCPCB upload files. |
| `hardware/tools/` | Scripts that generate the schematics, placement, routing and outputs. |
| `hardware/archive/` | Schematics of the nRF52840 variant drawn during the review. |
| `firmware/rev0.1-stm32/` | Rev 0.1 firmware, for reference only. |
| `cad/` | STEP models of both boards and how they sit in the probe. |
| `docs/` | Design notes, review comparison, checklist, test plan, flashing, future work. |

## The two boards

| | Board A - sensor | Board B - power |
|---|---|---|
| Position on probe | Front (-Y), sensors face the magnet | Back (+Y), battery-clip side |
| Outline | 23.5 x 21.0 mm with lower tab | 23.5 x 17.8 mm |
| Stack | 6-layer, 0.8 mm | 6-layer, 0.8 mm |
| Checks | rule check 0 errors, 0 unconnected | rule check 0 errors, 0 unconnected |

| | Outer face | Inner face |
|---|---|---|
| Board A | ![A outer](docs/images/fusion_board_A_outer_rev02.png) | ![A inner](docs/images/fusion_board_A_inner_rev02b.png) |
| Board B | ![B outer](docs/images/fusion_board_B_outer_rev02b.png) | ![B inner](docs/images/fusion_board_B_inner_rev02.png) |

Schematics: [board A](hardware/docs/probe_sensor_A/probe_sensor_A_schematic.pdf),
[board B](hardware/docs/probe_power_B/probe_power_B_schematic.pdf).

![Board A schematic](docs/images/probe_sensor_A_schematic.png)

## Look: black board, gold wordmark

The intended finish: black solder mask, white legend, and "lemonzest" in Open Cherry (tightened spacing) as
exposed ENIG gold on the tab of board A. No miniMonster logo appears on these open-source boards - the mM mark is
shopkeeper's trademark. This is a rendering only (`hardware/mockup/`, made by `hardware/tools/silk_mockup.py`);
the fabrication files carry the battery polarity legend but not the wordmark.

| Board A | Board B |
|---|---|
| ![A branded](docs/images/probe_sensor_A_outer_branded.png) | ![B branded](docs/images/probe_power_B_outer_branded.png) |

Panel for fabrication (two probes):

![Panel](docs/images/panel_top.png)

## Read next

1. [docs/feedback-review.md](docs/feedback-review.md) - how rev 0.1 compared with the review, and what rev 0.2 did.
2. [docs/design-notes.md](docs/design-notes.md) - decisions, pin map, board link.
3. [docs/pre-order-checklist.md](docs/pre-order-checklist.md) - what must be verified before fabrication.
4. [docs/how-it-works.md](docs/how-it-works.md) - how the probe triggers and what limits its accuracy.
5. [docs/flashing.md](docs/flashing.md) - firmware status and programming over SWD.
6. [docs/setup-and-use.md](docs/setup-and-use.md) - assembly, battery, wiring to the machine.
7. [docs/test-plan.md](docs/test-plan.md) - bring-up and measurement plan.
8. [docs/future-work.md](docs/future-work.md) - open items and next revisions.
9. [docs/assembly-cost-estimate.md](docs/assembly-cost-estimate.md) - rev 0.1 quote; rev 0.2 not yet quoted.

## Credits and license

- Probe mechanism and requirements: shopkeeper and contributors in the miniMonster automation Discord (Dan Mills, Richie Rich and others).
- Rev 0.2 design review: k1.
- Board design: generated with Claude Code driving KiCad through the KiCAD-MCP-Server and Freerouting, directed by djroomba.
- License: not chosen yet. Until a license file is added, no reuse rights are granted.
