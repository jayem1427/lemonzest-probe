# LemonZest

### A wireless touch probe for CNC machines. No wires, no radio, no switch contacts.

<p align="center">
  <img src="docs/images/fusion_hero_rev05.png" alt="The LemonZest probe with its board" width="420">
</p>

LemonZest finds the edge of your part by feeling a magnet move. A spring-loaded stylus lifts a 3 mm magnet by a
few microns, two magnetometers watch it from 1 mm away, and four infrared LEDs tell the machine. The whole
probe runs from one black-and-gold board the size of a postage stamp, charges over USB-C, and sleeps on under
a microamp.

It is being designed in the open in the miniMonster automation Discord
(`#lemonzest-probing-and-tool-setting`). The mechanics are shopkeeper's; this repo holds the electronics,
firmware, simulations, CAD and test plan.

> **Where it stands: rev 0.5, designed and simulated, not yet built.** No board has been made or powered, and
> the firmware has only run on a simulated chip. Every performance figure on this page is a prediction. If you
> lay out boards or build probes for a living, the most useful thing you can do is try to break it:
> start with [what still needs checking](docs/pre-order-checklist.md).

## See it work

![How the probe senses a touch](docs/images/mechanism.gif)

Push the stylus sideways and it tips on its seat. Push it up and it lifts. Either way a piston rises, and the
magnet in it moves toward one sensor and away from the other. The firmware subtracts the two readings, so a
stray field from a spindle motor or a servo, which reaches both sensors equally, drops out.
[The full explanation](docs/how-it-works.md) has the numbers.

## Why it is interesting

| | |
|---|---|
| **Nothing to wear out in the trigger** | No kinematic contacts carrying current. The trigger is a magnetic measurement. |
| **Two sensors, one difference** | Two 3-axis magnetometers 5.6 mm apart, read at the same instant on separate buses. Uniform stray fields cancel. |
| **Microns, on paper** | Predicted to trigger after about 6 um of sideways tip travel, with about 1 um of spread at 100 mm/min. Simulated, best case. |
| **One board, fully assembled by the fab** | 23.5 x 20.3 mm, six layers, parts on both faces. The only hand soldering is two battery wires. |
| **Light all round** | Four wide-angle 940 nm LEDs, two on the front and two on the back. No radio to pair or certify. |
| **Sleeps like a rock** | 577 nA sleep budget from a 36 mAh cell. Wakes on motion when the tool changer picks it up. |
| **USB-C charging** | The charger also does the power path, the sensor supply and the battery measurement. |
| **A wire for day one** | A 30 V open-drain output on the board, so it can be tested on a machine before any receiver exists. |
| **Over-travel alarm** | A second, much higher level is meant to raise an alarm before the sensors run out of range. The predicted margin is small and is one of the first things to measure. |

## The board

| Front | Back (faces the magnet) |
|---|---|
| ![Front](docs/images/probe_sensor_A_outer_rev05.png) | ![Back](docs/images/probe_sensor_A_inner_rev05.png) |

Black solder mask, gold finish. The wordmark is bare gold-plated copper showing through the mask, and it is in
the fabrication files, so it arrives that way from the fab.

| On the front | On the back |
|---|---|
| MSPM0G3519 microcontroller, USB-C, BQ25155 charger, 1.8 V regulator, zero button, two status LEDs, two IR LEDs, battery pads, wired output | two MLX90394 magnetometers, LIS2DW12 accelerometer, two IR LEDs, programming pads |

| On the probe | From the USB side | From behind |
|---|---|---|
| ![Front](docs/images/fusion_front_rev05.png) | ![Side](docs/images/fusion_side_rev05.png) | ![Back](docs/images/fusion_back_rev05.png) |

The board was placed in the probe model and checked against every visible part: nothing collides. Renders are
generated from the design files. Parts marked "not fitted" in the schematic are drawn as if fitted.

## The numbers

| | Value | From |
|---|---|---|
| Tip travel to trigger | about 6 um sideways, 2.5 um from below | [magnet simulation](docs/simulation.md) |
| Signal | about 24 counts per um of magnet lift | magnet simulation |
| Trigger spread from sensor noise | about 1 um at 100 mm/min | [noise simulation](docs/simulation.md), best case |
| Over-travel alarm | about 0.56 mm sideways at the tip | magnet simulation |
| Sleep current | 577 nA budget (957 nA with motion wake running) | [logic checks](docs/logic-checks.md) |
| Supply during an IR code | stays above 3.15 V on a low cell | [supply simulation](docs/simulation.md) |
| Firmware | about 4.5 kB of C, no RTOS, 18 simulated checks passing | [firmware](firmware/rev0.4-mspm0/README.md) |
| Design checks | 0 failures, 13 warnings, all listed | [logic checks](docs/logic-checks.md) |

![Magnet simulation](docs/images/sim_magnet.png)

None of this is a measurement. The [test plan](docs/test-plan.md) lists each prediction next to the test that
will prove it right or wrong.

## What is in the box

| Folder | What |
|---|---|
| [`hardware/probe_sensor_A/`](hardware/probe_sensor_A/) | The board: KiCad 10 project. [Schematic PDF](hardware/docs/probe_sensor_A/probe_sensor_A_schematic.pdf). |
| [`hardware/panel/`](hardware/panel/) | Two boards in a 40 x 60 mm panel, with the JLCPCB upload files (gerbers, parts list, placement). |
| [`hardware/tools/`](hardware/tools/) | The scripts that drew, checked and exported the board. |
| [`firmware/rev0.4-mspm0/`](firmware/rev0.4-mspm0/README.md) | Firmware 0.4.1 with a ready-built hex and an emulated-chip test. |
| [`sim/`](sim/) | Magnet field, supply and sensor-noise simulations. |
| [`cad/`](cad/README.md) | The whole probe with the board placed (STEP and Fusion archive), shared with shopkeeper's permission. |
| [`receiver/`](receiver/README.md) | The plan for the IR receiver at the machine: off-the-shelf parts first, then a board. |
| [`docs/`](docs/) | How it works, how to build and test it, what was reviewed, what is still open. |
| `hardware/archive/` | Earlier directions: the nRF52840 radio variant and the rear board dropped in rev 0.5. |

![Panel](docs/images/panel_top_rev05.png)

## New in rev 0.5

- One board instead of two. The rear board is gone.
- Four wide-angle IR LEDs at the outer edges, two on each face.
- The wired test output moved onto the board.
- The gold wordmark is real copper in the fabrication files, placed where the probe body does not hide it.

Earlier revisions and the review rounds are in [docs/feedback-review.md](docs/feedback-review.md).

## Help wanted

- **Board designers:** read [docs/limitations.md](docs/limitations.md), then pull the layout apart. The board
  was generated by an AI assistant driving KiCad and an autorouter. It passes its rule checks and its own
  logic checks, which is not the same as being right.
- **Anyone with the parts on a bench:** an MSPM0 LaunchPad, a BQ25155 module and two MLX90394 breakouts would
  test the firmware before a board exists ([docs/future-work.md](docs/future-work.md)).
- **Probe users:** tell us what your controller wants from a receiver ([receiver/README.md](receiver/README.md)).

## Read next

1. [docs/how-it-works.md](docs/how-it-works.md) - the mechanism and what limits accuracy.
2. [docs/simulation.md](docs/simulation.md) - what was computed, what it found, and what it cannot tell.
3. [docs/limitations.md](docs/limitations.md) - what a generated design can and cannot be trusted for.
4. [docs/pre-order-checklist.md](docs/pre-order-checklist.md) - open questions and what must be verified before fabrication.
5. [docs/future-work.md](docs/future-work.md) - next steps, in order.
6. [docs/design-notes.md](docs/design-notes.md) - power tree, decisions, pin map, what changed in rev 0.5.
7. [docs/setup-and-use.md](docs/setup-and-use.md) and [docs/test-plan.md](docs/test-plan.md) - assembly, use, bring-up and measurement.
8. [docs/flashing.md](docs/flashing.md) - programming the board.
9. [docs/logic-checks.md](docs/logic-checks.md) - generated checks of the design against its own rules.
10. [docs/assembly-cost-estimate.md](docs/assembly-cost-estimate.md) - the rev 0.1 quote; rev 0.5 is not yet quoted.

## Credits and license

- Probe mechanism and requirements: shopkeeper and contributors in the miniMonster automation Discord (Dan Mills, Richie Rich and others).
- Design reviews: k1.
- Board design: generated with Claude Code driving KiCad through the KiCAD-MCP-Server and Freerouting, directed by djroomba.
- License: not chosen yet. Until a license file is added, no reuse rights are granted.
