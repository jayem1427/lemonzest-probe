# LemonZest touch probe - electronics

Test-bed electronics for the LemonZest wireless touch probe being designed in the miniMonster automation
Discord (`#lemonzest-probing-and-tool-setting`). The probe mechanics are shopkeeper's design (`probe v218`);
this repo holds the two circuit boards that bolt onto it, their documentation, and the plan for proving them out.

**Status: rev 0.3, untested design.** Nothing here has been built or powered, and there is no firmware for this
revision yet. Read [docs/pre-order-checklist.md](docs/pre-order-checklist.md) before ordering boards.

Rev 0.3 follows k1's second review on 2026-11-30. [docs/feedback-review.md](docs/feedback-review.md) covers both
review rounds, including where the rev 0.2 write-up contradicted itself.
Earlier revisions are kept at the git tags `rev0.1` and `rev0.2`.

| Board A, outer face | Board A, inner face |
|---|---|
| ![A outer](docs/images/probe_sensor_A_outer_rev03.png) | ![A inner](docs/images/probe_sensor_A_inner_rev03.png) |

| Board B, outer face | Board B, inner face |
|---|---|
| ![B outer](docs/images/probe_power_B_outer_rev03.png) | ![B inner](docs/images/probe_power_B_inner_rev03.png) |

These are renderings with the intended finish (black mask, gold "lemonzest" wordmark); the wordmark is not in the
fabrication files. No miniMonster logo appears on these open-source boards - the mM mark is shopkeeper's trademark.

## What changed

| | Rev 0.1 | Rev 0.2 | Rev 0.3 |
|---|---|---|---|
| MCU | STM32L412, USB bootloader | TI MSPM0G3519, SWD | same |
| Magnetometers | 2x MLX90393 (SPI) | 2x MLX90394 (I2C), fed from an MCU pin | fed from the charger's switched 1.8 V output |
| Charger, protection, regulator | three parts, 3.3 V linear | three parts, 1.8 V switching | one BQ25155 plus a 25 nA TPS7A02 for the MCU |
| Battery voltage | divider | divider (300 nA) | read from the BQ25155 |
| LED drive | pin sinks | one FET per LED | status LEDs straight from pins; one FET for all four IR LEDs |
| Board B | regulator, charger | charger, protector, regulator, LEDs | battery pads, two IR LEDs, test output |
| Sleep budget | not counted | not counted | 577 nA (see logic checks) |
| Layers | 4 and 2 | 6 on both | 6 on both, one via-in-pad |
| Panel | one probe | two probes | two probes |

## What is here

| Path | Contents |
|---|---|
| `hardware/probe_sensor_A/` | KiCad 10 project - board A (front): sensors, MCU, charger. |
| `hardware/probe_power_B/` | KiCad 10 project - board B (back): battery pads, IR LEDs, test output. |
| `hardware/lib/` | Project symbols and footprints (MLX90394, MSPM0, BQ25155, TPS7A02, FemtoFET, ...). |
| `hardware/docs/<board>/` | Generated outputs: schematic PDF, face drawings, renders, BOM, STEP, `fab/` Gerbers + drill + pick-and-place. |
| `hardware/panel/` | Two probes (2x board A, 2x board B) in one 66 x 61 mm panel, with JLCPCB upload files. |
| `hardware/tools/` | Scripts that generate the schematics, placement, routing, outputs and checks. |
| `hardware/archive/` | Schematics of the nRF52840 variant drawn during the first review. |
| `firmware/rev0.1-stm32/` | Rev 0.1 firmware, for reference only. |
| `cad/` | STEP models of both boards and how they sit in the probe. |
| `docs/` | Design notes, review comparison, logic checks, checklist, test plan, flashing, future work. |

## The two boards

| | Board A | Board B |
|---|---|---|
| Position on probe | Front (-Y), sensors face the magnet | Back (+Y), battery-clip side |
| Outline | 23.5 x 21.0 mm with lower tab | 23.5 x 17.8 mm |
| Stack | 6-layer, 0.8 mm | 6-layer, 0.8 mm |
| Routing | 0 open nets, matches schematic | 0 open nets, matches schematic |

Rule-check leftovers and design-logic checks: [docs/logic-checks.md](docs/logic-checks.md) (generated).

Schematics: [board A](hardware/docs/probe_sensor_A/probe_sensor_A_schematic.pdf),
[board B](hardware/docs/probe_power_B/probe_power_B_schematic.pdf).

![Board A schematic](docs/images/probe_sensor_A_schematic_rev03.png)

Panel for fabrication (two probes):

![Panel](docs/images/panel_top_rev03.png)

## On the probe

The Fusion model has not been updated for rev 0.3 yet. These views show the rev 0.2 boards; the outlines,
thickness and mounting are unchanged.

| Front (board A) | Back (board B) |
|---|---|
| ![Assembly, front](docs/images/fusion_assembly_rev02.png) | ![Assembly, back](docs/images/fusion_assembly_back_rev02.png) |

## Read next

1. [docs/feedback-review.md](docs/feedback-review.md) - both review rounds and what each revision did with them.
2. [docs/design-notes.md](docs/design-notes.md) - power tree, decisions, pin map, board link.
3. [docs/logic-checks.md](docs/logic-checks.md) - generated checks of the design against its own rules.
4. [docs/pre-order-checklist.md](docs/pre-order-checklist.md) - what must be verified before fabrication.
5. [docs/how-it-works.md](docs/how-it-works.md) - how the probe triggers and what limits its accuracy.
6. [docs/flashing.md](docs/flashing.md) - firmware status and programming over SWD.
7. [docs/setup-and-use.md](docs/setup-and-use.md) - assembly, battery, wiring to the machine (written for rev 0.1).
8. [docs/test-plan.md](docs/test-plan.md) - bring-up and measurement plan (written for rev 0.1).
9. [docs/future-work.md](docs/future-work.md) - open items and next revisions.
10. [docs/assembly-cost-estimate.md](docs/assembly-cost-estimate.md) - rev 0.1 quote; rev 0.3 not yet quoted.

## Credits and license

- Probe mechanism and requirements: shopkeeper and contributors in the miniMonster automation Discord (Dan Mills, Richie Rich and others).
- Design reviews: k1.
- Board design: generated with Claude Code driving KiCad through the KiCAD-MCP-Server and Freerouting, directed by djroomba.
- License: not chosen yet. Until a license file is added, no reuse rights are granted.
