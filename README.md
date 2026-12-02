# LemonZest touch probe

The LemonZest wireless touch probe is being designed in the miniMonster automation Discord
(`#lemonzest-probing-and-tool-setting`). This repo is for the whole system. Today it holds the electronics
(circuit boards and firmware), simulations of the sensing and the supply, the plan for the IR receiver, the
documentation and the test plan. The probe mechanics
are shopkeeper's design (`probe mule v201`); the model is in [`cad/`](cad/README.md) with his permission.

![The probe: front, USB side, back](docs/images/probe_overview_rev041.png)

The probe as modelled today, in its tool holder: the sensor board (board A, rev 0.4.1) on the front, the USB
port on its right edge, and the printed battery shell on the back. These are screenshots of the Fusion model,
not photographs; nothing has been built. The visible model shows no cover over the board.

| Body, front | Body, from below |
|---|---|
| ![Body front](docs/images/probe_body_front_rev041.png) | ![Body from below](docs/images/probe_body_low_rev041.png) |

## How it triggers

![Mechanism animation](docs/images/mechanism.gif)

A touch tips the stylus carrier, the carrier lifts a piston, and a magnet in the piston moves between two
sensors on the board. The picture is drawn from a section of the model and a computed field; the motion is
exaggerated. More in [docs/how-it-works.md](docs/how-it-works.md) and [docs/simulation.md](docs/simulation.md).

**Status: rev 0.4.1, untested design.** No board has been made or powered. Firmware 0.4.1 exists and passes a
simulated run, but has never run on hardware. Rev 0.4.1 moves one resistor (R24) and one via on board A out
from under a screw head; nothing else changed. **Rev 0.5 is planned, not drawn:** shopkeeper has confirmed there is no rear board, so board B goes, and the four IR LEDs move
to the lower outer edges, front and back ([docs/future-work.md](docs/future-work.md)). The files here are still rev 0.4.1. Read [docs/limitations.md](docs/limitations.md) and
[docs/pre-order-checklist.md](docs/pre-order-checklist.md) before ordering boards.

Rev 0.4 follows the discussion of 2026-11-30 (k1, shopkeeper, Dan Mills). The short version:

- **Board A is now the whole probe.** Sensors, MCU, charger, USB, cell pads and four IR LEDs are all on it.
- **Board B is optional.** It adds two rear-facing IR LEDs and the wired test output, on four wires.
- The boards are drawn to the final mule model, `probe mule v201`.

[docs/feedback-review.md](docs/feedback-review.md) covers all three review rounds, including what earlier write-ups
got wrong. Earlier revisions are kept at the git tags `rev0.1`, `rev0.2` and `rev0.3`.

| Board A, outer face | Board A, inner face |
|---|---|
| ![A outer](docs/images/probe_sensor_A_outer_rev041.png) | ![A inner](docs/images/probe_sensor_A_inner_rev041.png) |

| Board B, outer face | Board B, inner face |
|---|---|
| ![B outer](docs/images/probe_power_B_outer_rev041.png) | ![B inner](docs/images/probe_power_B_inner_rev041.png) |

These are renderings with the intended finish (black mask, gold "lemonzest" wordmark); the wordmark is not in the
fabrication files. Unfitted option parts are drawn as if fitted, the two side-firing LEDs have no 3D model (bare
pads at the left and right edges of the inner face), and the link holes are drawn with a pin header.
No miniMonster logo appears on these open-source boards - the mM mark is shopkeeper's trademark.

## What changed

| | Rev 0.2 | Rev 0.3 | Rev 0.4 |
|---|---|---|---|
| Mechanical model | probe v218 | probe v218 | probe mule v201 (board A tab 0.75 mm shorter) |
| Board A | sensors, MCU | plus charger and regulator | plus cell pads and four IR LEDs: works alone |
| Board B | charger, protector, regulator, LEDs | battery pads, two IR LEDs, test output | optional: two rear IR LEDs, test output |
| Link between boards | 8 wires | 8 wires | 4 wires (PMID, IR_K, TRIG_OUT, GND) |
| IR LEDs | 2 + 2, one FET each board | 2 + 2, one FET | 2 forward + 2 side-firing on A, 2 rear on B, one FET |
| Cell protection | XB6042 | none (BQ25155 only) | XB6042 footprint, not fitted, bypassed by a 0R |
| MCU | TI MSPM0G3519, SWD | same | same |
| Charger and regulator | three parts | one BQ25155 plus a 25 nA TPS7A02 | same |
| Sleep budget | not counted | 577 nA | 577 nA (see logic checks) |
| Layers | 6 on both | 6 on both, one via-in-pad | same |
| Assembly BOM | - | 24 lines | 24 lines (two values merged, two parts added) |

## What is here

| Path | Contents |
|---|---|
| `hardware/probe_sensor_A/` | KiCad 10 project - board A (front): the whole probe. |
| `hardware/probe_power_B/` | KiCad 10 project - board B (back, optional): rear IR LEDs, wired test output. |
| `hardware/lib/` | Project symbols and footprints (MLX90394, MSPM0, BQ25155, TPS7A02, FemtoFET, ...). |
| `hardware/docs/<board>/` | Generated outputs: schematic PDF, face drawings, renders, BOM, STEP, `fab/` Gerbers + drill + pick-and-place. |
| `hardware/docs/mech/` | DXF per board: outline, mounting holes, magnetometer centres, keep-out. For anyone laying it out by hand. |
| `hardware/panel/` | Two probes (2x board A, 2x board B) in one 66 x 60 mm panel, with JLCPCB upload files. |
| `hardware/tools/` | Scripts that generate the schematics, placement, routing, outputs and checks. `gen_sch.py` is the netlist. |
| `hardware/archive/` | Schematics of the nRF52840 variant drawn during the first review. |
| `firmware/rev0.4-mspm0/` | Rev 0.4 firmware (C, MSPM0G3519) with a simulated-board test. Never run on hardware. |
| `sim/` | Simulations: magnet field at the sensors, supply during the IR codes. |
| `receiver/` | Plan for the IR receiver: off-the-shelf first, then a custom board. Nothing drawn yet. |
| `cad/` | The probe model with the board placed (STEP and Fusion archive), and STEP models of the boards. |
| `docs/` | How it works, simulation, design notes, reviews, limitations, logic checks, checklist, test plan, flashing, next steps. |

## The two boards

| | Board A | Board B (optional) |
|---|---|---|
| Position on probe | Front (-Y), sensors face the magnet | Back (+Y) |
| Outline | 23.5 x 20.3 mm with lower tab | 23.5 x 17.8 mm |
| Stack | 6-layer, 0.8 mm | 6-layer, 0.8 mm |
| Routing | 0 open nets, matches schematic | 0 open nets, matches schematic |
| Hand soldering | two cell wires | four link wires |

Rule-check leftovers and design-logic checks: [docs/logic-checks.md](docs/logic-checks.md) (generated).

Schematics: [board A](hardware/docs/probe_sensor_A/probe_sensor_A_schematic.pdf),
[board B](hardware/docs/probe_power_B/probe_power_B_schematic.pdf).

![Board A schematic](docs/images/probe_sensor_A_schematic_rev04.png)

Panel for fabrication (two probes):

![Panel](docs/images/panel_top_rev041.png)

## On the probe

The rev 0.4.1 boards placed in `probe mule v201` and checked for collisions against its visible parts:

- **Board A** sits on its three standoffs and clears the body, the cell, the mechanism and all three screw
  heads. In rev 0.4 resistor R24 was 0.33 mm under the lower-left screw head; rev 0.4.1 moves it up beside the
  zero button. The only contact left is the board resting on its standoffs.
- **Board B occupies the same space as the printed battery shell.** It is one or the other as drawn, so board B
  is hidden in the model. See [docs/board-b-decision.md](docs/board-b-decision.md).
- The gold wordmark on the lower tab is half hidden behind the body's bottom ring when the board is fitted.

| Front (board A) | R24 clear of the screw head |
|---|---|
| ![Assembly, front](docs/images/fusion_assembly_rev041.png) | ![R24](docs/images/fusion_r24_clear_rev041.png) |

| Back, with the battery shell | Back, board B option (shell hidden) |
|---|---|
| ![Back](docs/images/fusion_assembly_back_rev041.png) | ![Board B](docs/images/fusion_board_B_option_rev041.png) |

The header pins drawn in the link holes are not fitted.

## Read next

1. [docs/how-it-works.md](docs/how-it-works.md) - the mechanism, the animation, and what limits accuracy.
2. [docs/simulation.md](docs/simulation.md) - what was computed, what it found, and what it cannot tell.
3. [docs/limitations.md](docs/limitations.md) - what a generated design like this can and cannot be trusted for.
4. [docs/pre-order-checklist.md](docs/pre-order-checklist.md) - open questions and what must be verified before fabrication.
5. [docs/future-work.md](docs/future-work.md) - next steps, in order.
6. [receiver/README.md](receiver/README.md) - the IR receiver plan.
7. [docs/design-notes.md](docs/design-notes.md) - power tree, decisions, pin map, board link.
8. [docs/logic-checks.md](docs/logic-checks.md) - generated checks of the design against its own rules.
9. [docs/board-b-decision.md](docs/board-b-decision.md) - the case for keeping board B and the case for dropping it.
10. [docs/flashing.md](docs/flashing.md) and [firmware/rev0.4-mspm0/](firmware/rev0.4-mspm0/README.md) - firmware, how it was checked, programming.
11. [docs/setup-and-use.md](docs/setup-and-use.md) and [docs/test-plan.md](docs/test-plan.md) - assembly, use, bring-up and measurement.
12. [docs/feedback-review.md](docs/feedback-review.md) - the three review rounds (history).
13. [docs/assembly-cost-estimate.md](docs/assembly-cost-estimate.md) - rev 0.1 quote; rev 0.4.1 not yet quoted.

## Credits and license

- Probe mechanism and requirements: shopkeeper and contributors in the miniMonster automation Discord (Dan Mills, Richie Rich and others).
- Design reviews: k1.
- Board design: generated with Claude Code driving KiCad through the KiCAD-MCP-Server and Freerouting, directed by djroomba.
- License: not chosen yet. Until a license file is added, no reuse rights are granted.
