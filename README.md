# LemonZest touch probe - electronics

Test-bed electronics for the LemonZest wireless touch probe being designed in the miniMonster automation
Discord (`#lemonzest-probing-and-tool-setting`). The probe mechanics are shopkeeper's design (`probe v218`);
this repo holds the two circuit boards that bolt onto it, their documentation, and the plan for proving them out.

**Status: untested design.** Nothing here has been built or powered. Read
[docs/pre-order-checklist.md](docs/pre-order-checklist.md) before ordering boards.

| Front (board A) | Back (board B) |
|---|---|
| ![Assembly, front](docs/images/fusion_assembly.png) | ![Assembly, back](docs/images/fusion_assembly_back.png) |

## What is here

| Path | Contents |
|---|---|
| `hardware/probe_sensor_A/` | KiCad 10 project - sensor board (front). 2x MLX90393, STM32L412, LIS2DH12, USB-C, LEDs, zero button. 4-layer, 0.8 mm. |
| `hardware/probe_power_B/` | KiCad 10 project - power board (back). Li-ion charger, cell protection, 3.3 V regulator, IR LEDs, NPN output. 2-layer, 0.6 mm. |
| `hardware/lib/` | Project symbol library (MLX90393). |
| `hardware/docs/<board>/` | Generated outputs: schematic PDF/PNG, face drawings, renders, BOM, STEP, `fab/` Gerbers + drill + pick-and-place. |
| `hardware/tools/` | Scripts that generate the schematics, placement, routing and outputs. |
| `firmware/` | PlatformIO firmware for board A (v0.1.0, compiles, not yet run on hardware) and a prebuilt image. |
| `hardware/panel/` | Both boards combined in one 4-layer fabrication panel, with JLCPCB upload files. |
| `cad/` | STEP models of both boards and how they sit in the probe. |
| `docs/` | How it works, design notes, test plan, future work, pre-order checklist. |

## The two boards

| | Board A - sensor | Board B - power |
|---|---|---|
| Position on probe | Front (-Y), sensors face the magnet | Back (+Y), battery-clip side |
| Outline | 23.5 x 21.0 mm with lower tab | 23.5 x 17.8 mm |
| Stack | 4-layer, 0.8 mm | 2-layer, 0.6 mm |
| Checks | ERC 0, DRC 0 unconnected | ERC 0, DRC 0 unconnected |

| | Outer face | Inner face |
|---|---|---|
| Board A | ![A outer](docs/images/fusion_board_A_outer.png) | ![A inner](docs/images/fusion_board_A_inner.png) |
| Board B | ![B outer](docs/images/fusion_board_B_outer.png) | ![B inner](docs/images/fusion_board_B_inner.png) |

Schematics: [board A](hardware/docs/probe_sensor_A/probe_sensor_A_schematic.pdf),
[board B](hardware/docs/probe_power_B/probe_power_B_schematic.pdf).

## Look: black board, gold wordmark

The intended finish: black solder mask, white legend, and "lemonzest" in Open Cherry (tightened spacing) as
exposed ENIG gold on the tab of board A, plus "WIRELESS TOUCH PROBE" and a revision mark. No miniMonster logo
appears on these open-source boards - the mM mark is shopkeeper's trademark. This is a rendering only
(`hardware/mockup/`, made by `hardware/tools/silk_mockup.py`); the fabrication files do not carry it yet, and
the JLCPCB quote was for green mask with lead-free HASL.

| Board A | Board B |
|---|---|
| ![A branded](docs/images/probe_sensor_A_outer_branded.png) | ![B branded](docs/images/probe_power_B_outer_branded.png) |

Detailed STEP models with mask, pads, legend and the gold lettering are in `cad/*_detailed.step`; the Fusion
images above and below come from those.

## Read next

1. [docs/how-it-works.md](docs/how-it-works.md) - how the probe triggers and what limits its accuracy.
2. [docs/design-notes.md](docs/design-notes.md) - which Discord requirements drove which design choice, pin map, board link.
3. [docs/pre-order-checklist.md](docs/pre-order-checklist.md) - what must be verified before fabrication.
4. [docs/flashing.md](docs/flashing.md) - building and flashing the firmware.
5. [docs/setup-and-use.md](docs/setup-and-use.md) - assembly, battery, wiring to the machine, thresholds, daily use.
6. [docs/test-plan.md](docs/test-plan.md) - bring-up and measurement plan.
7. [docs/future-work.md](docs/future-work.md) - open items and next revisions.
8. [docs/assembly-cost-estimate.md](docs/assembly-cost-estimate.md) - estimated cost to have the boards built.

## Credits and license

- Probe mechanism and requirements: shopkeeper and contributors in the miniMonster automation Discord (Dan Mills, Richie Rich and others).
- Board design: generated with Claude Code driving KiCad through the KiCAD-MCP-Server and Freerouting, directed by djroomba.
- License: not chosen yet. Until a license file is added, no reuse rights are granted.
