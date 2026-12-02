# Review rounds

Round 1 (rev 0.1 against the first review) is below; round 2 (rev 0.2 against k1's second review, and where the write-up contradicted itself) follows it.

# How rev 0.1 stacked up against the review

Rev 0.1 was designed on 2026-11-29 from the Discord thread alone. On 2026-11-30 k1 reviewed it in the channel and
shopkeeper added notes. This page scores the first attempt against each point and says what rev 0.2 did about it.
Neither revision has been built, so "would it have worked" below is a judgement, not a measurement.

## Scorecard

Verdict: **hit** = rev 0.1 already did it, **partial** = right idea, wrong detail, **miss** = rev 0.1 did not do it.

### k1

| # | Feedback | Rev 0.1 | Verdict | Rev 0.2 |
|---|---|---|---|---|
| 1 | Use 6 layers: solid ground planes, quieter returns, and JLCPCB then includes filled vias | Board A 4 layers, board B 2 layers | miss | Both boards 6 layers, layers 2 and 5 are ground only |
| 2 | USB-C: G-Switch GT-USB-7010ASV (common at JLCPCB, in KiCad) | HRO TYPE-C-31-M-12 | partial (works, not the preferred part) | GT-USB-7010ASV |
| 3 | Tag-Connect TC2030-NL pads for the debugger | Six loose 1 mm test pads | partial (SWD was reachable, awkwardly) | TC2030-NL footprint on the inner face |
| 4 | Never use SOT packages; same parts exist as small leadless ones (e.g. TI CSD17381F4) | Six SOT-23 parts (FETs, NPN, regulator, charger, protector) | miss | No SOT anywhere: FemtoFETs, DFN charger, 1x1 mm protector, 6-ball regulator |
| 5 | Nothing here needs 3.3 V; 3.3 V is bad for low power | Everything on 3.3 V | miss | Everything on 1.8 V |
| 6 | Avoid linear regulators; the XC6206 is a poor one | XC6206 LDO | miss | TPS62840 switching regulator (60 nA quiescent) |
| 7 | MCU: something built for low power. nRF52840, then MSPM0G3507 / MSPM0G3519 ("more appropriate if you can live without USB") | STM32L412 | miss (k1 dislikes the ST range; the L4 is a low-power part but not his pick) | MSPM0G3519, QFN-32 |
| 8 | Program over SWD with a cheap probe; USB data not needed | USB DFU bootloader plus SWD pads | partial | SWD only; USB-C is charge-only |
| 9 | Status LED resistor far too small; use 10k-50k, green LEDs are efficient | 1k from 3.3 V (about 1.3 mA when lit) | miss | 10k from the battery (about 0.1-0.2 mA) |
| 10 | Accelerometer: LIS2DW12 ("400 nA is about as good as it gets") | LIS2DH12 | partial (same footprint, older and thirstier) | LIS2DW12 |
| 11 | IR LEDs straight from the battery with a low-side MOSFET - "this doesn't change" | Exactly that | hit (package aside) | Same circuit, FemtoFET |
| 12 | Keep IR modulation minimal; it costs latency | Firmware used short placeholder bursts | hit in intent | IR drive is on a UART pin that supports IrDA/Manchester framing |
| 13 | Magnetometer: MLX90394, not MLX90393 (newer, 1.7 V, lower noise) | MLX90393 (the part named in the original thread) | miss | MLX90394 |
| 14 | Gate the magnetometer supply; a 20 mA MCU pin can power them | Always powered | miss | Both sensors, their decoupling and pull-ups run from one high-drive pin |
| 15 | SPI preferred over I2C (no pull-ups, faster) | SPI (MLX90393) | hit | **Went backwards**: the MLX90394 is I2C-only. Mitigated with one bus per sensor and pull-ups on the switched rail |
| 16 | One TI BQ25190 for charging, regulation and protection | Three separate chips | miss | **Not adopted** - see below |
| 17 | The MCU can run directly from the battery (nRF) and feed the rest | LDO feeds everything | miss | Dropped with the nRF; MSPM0 needs 1.62-3.6 V, hence the buck |

### shopkeeper

| Feedback | Rev 0.1 | Verdict | Rev 0.2 |
|---|---|---|---|
| No mM logo on open-source work (trademark) | First branding mock-up used it | miss | Removed everywhere current; still in old git history |
| Black board, gold (ENIG) wordmark | Green/HASL | miss | Mock-up and Fusion model are black with gold "lemonzest" |
| Battery + and - pads are backwards (round vs square) | Square pad was + | miss | Square pad is now B-, round pad B+, with legend. Needs confirming against the battery clip |
| "For the mule anything goes; if the battery lasts a day that's fine" | - | - | Explains why some of the list is deferred |
| Ignore the wireless features for now | No radio | hit | No radio |
| IR sends short codes: hit, alarm, low battery, ready | Firmware placeholder | partial | Firmware matter; hardware supports it |
| N42 magnet instead of N35, 0.2 mm further away | - | not a board item | Board unchanged; sensor range check in the pre-order list still applies |
| Sub-1 ms from hit to transmit | Shared trigger line, SPI | hit in design | MLX90394 start-up 0.15 ms and 400 kHz I2C read per sensor; needs measuring |

**Count for k1's 17 points: 3 hits, 4 partial, 10 misses.**

## Would rev 0.1 have worked without the feedback?

Probably yes as a bench test mule, and no as the low-power product.

- **Function.** Nothing in the review said rev 0.1 would fail to power up, read the sensors or trigger. It used
  conventional parts, the pinouts were checked, the firmware compiled, and USB DFU made it easy to flash. The
  misses are about efficiency, noise margin, robustness and serviceability, not basic operation.
- **Battery life.** This is where it fell short. A 3.3 V rail through a linear regulator, an always-powered
  MLX90393 pair, and a 1.3 mA indicator would have given days to weeks on 35 mAh, against the "few weeks
  between charges" target. Shopkeeper's own bar for the mule was one day, which rev 0.1 very likely met.
- **Measurement quality.** Four layers without solid planes on a board whose whole job is resolving small field
  changes was a real risk k1 caught. It might have worked; it would have been harder to trust.
- **The battery pad marking** could have led to a cell soldered in backwards. That one mattered.
- **What neither revision settles:** whether the magnet's field stays inside the sensor's range, how repeatable
  the Hirth seat is, and trigger latency. Those need hardware.

So the first attempt was a plausible first prototype and a poor final design. The review moved it from "would
probably run" toward "worth building more than once".

## Where rev 0.2 does not follow the review

- **BQ25190 not used.** It is a 30-ball chip-scale part, it needs the MCU to configure it over I2C, and its
  default rail states were not verified. A wrong default means a board that never starts. For a test board the
  charger, protector and regulator are separate parts that work with no firmware. Shopkeeper's "for the mule
  anything goes" supports this; the BQ25190 is listed in [future-work.md](future-work.md) for the shrunk version.
- **I2C magnetometers** (point 15) - a consequence of choosing the MLX90394.
- **Battery sense divider** draws about 0.3 uA continuously. k1 would likely object; it can be left unfitted.
- **An nRF52840 version** was drawn and routed first (k1's pick at 12:30 AM) and then set aside when he moved to
  the MSPM0. Its schematics are in `hardware/archive/rev0.2-nrf52840/`.

## What it cost

Rev 0.2 lost things rev 0.1 had: working (if untested) firmware, a real JLCPCB quote, and parts that were all in
JLCPCB stock. The MSPM0G3519 in QFN and the MLX90394 are not stocked there and must be ordered in.

---

# Round 2: k1's review of rev 0.2 (2026-11-30, 1:43 to 2:33 AM) and rev 0.3

## What k1 asked for, and what rev 0.3 did

| # | k1 | Rev 0.3 |
|---|---|---|
| 1 | Remove XB6042, TPS62840, MCP73831 and the battery-sense divider; add BQ25155 | Done |
| 2 | Power all LEDs from PMID (stops over-discharge) | Done |
| 3 | Power the magnetometers and their I2C pull-ups from the BQ25155 switched LDO | Done |
| 4 | Add a fixed 1.8 V TPS7A02 (X2SON) from PMID to the MCU supply | Done |
| 5 | Add an unfitted 0R from the BQ25155 1.8 V always-on rail to the MCU supply | Done (R21) |
| 6 | MCU and accelerometer on the MCU supply | Done |
| 7 | ACC_INT1: rely on the internal pull, keep an unfitted 100k | Done (R14) |
| 8 | One FET for all four IR LEDs | Done |
| 9 | Status LEDs: no FETs, PMID -> LED -> resistor -> pin, high-Vf blue | Done, blue and white. See the note below |
| 10 | Remove LED_B from board B | Done |
| 11 | Consider the BGA MSPM0 "if all the IO is at the edges (big big if)" | Not done: 0.35 mm pitch, NRST / PA1 / PA5 one row in |
| 12 | "BGA with JLC costs a lot to x-ray" (said of the BQ25190) | Accepted cost: the BQ25155 he then chose is also chip-scale |

One point where the arithmetic disagrees with the review: k1 said a red LED "is probably fine" for direct drive.
With the LED fed from PMID (4.2 V) and the pin at 1.8 V, a red LED sees 2.4 V when "off" and needs only about
1.5 V, so it would stay lit. Blue or white (about 2.3 V) is marginal on battery and may glow faintly on USB.
This is raised as a question, not settled.

One thing rev 0.3 does differently from the list: the charger has **its own I2C bus pulled up to the always-on
rail**. If its bus were pulled up by the switched sensor rail (item 3 read literally for every bus), switching
that rail off would also cut the only way to switch it back on.

## Where the rev 0.2 write-up contradicted itself

k1's comment at 1:59 AM was "its logic is inconsistent". He was right, and it was not the only case.

1. **Chip-scale parts.** The BQ25190 was turned down as "a 30-ball chip-scale part" while the same design used a
   chip-scale regulator (TPS62840) and 1.0 x 0.6 mm FETs. The package was not the real reason; the unverified
   defaults were. (k1, 1:59 AM)
2. **"Defaults were not verified"** was given as a reason not to use the part. Verifying them took one datasheet
   read. That was a skipped check presented as a design decision.
3. **Low power.** The write-up counted nanoamps for the regulator and then kept a divider drawing 300 nA, with
   the note "k1 would likely object". Shipping something already expected to be rejected is not a decision.
   (k1: "300nA is a metric shitload")
4. **Fewer, smaller parts.** Five FETs, each with a pull-down, where two FETs and no pull-down network do the
   same job; the IR signal alone had two FETs.
5. **LED_B on board B** had no stated purpose beside a charge LED on the same board. (k1: "I don't know what
   LED_B is")
6. **Rule check.** The README said "rule check 0 errors" while the checklist listed leftover rule-check items.

## Slips caught while making rev 0.3

These were caught by a check before anything was pushed, which is the point of the new script:

- The first rev 0.3 placement put the charger and its capacitors in the strip shopkeeper asked to keep clear
  behind the sensors. Moved; the strip is now tested from the routed board.
- The assembly BOM listed the new 2.2 uF capacitors as a 2.2 uH inductor, because the value "2u2" was still keyed
  to the old regulator's inductor. Fixed; BOM descriptions are now compared with their footprints.
- The BQ25155 was first assumed to have a pin for enabling its LDO. It does not (that is the BQ25150); the LDO is
  I2C-only, which is what forces the separate charger bus.

## Checks added

`hardware/tools/checks.py` runs on the netlist and the generated files and writes
[logic-checks.md](logic-checks.md). It applies every stated rule to every part: a rule that is not kept by the
whole design is reported as "not claimed" and must not be used to reject an alternative. Run against the rev 0.2
netlist it reports the duplicated IR FET and the chip-scale regulator.

---

# Round 3: the discussion of 2026-11-30 (2:39 AM to 6:28 PM) and rev 0.4

## What was said, and what rev 0.4 did

| # | Who | Point | Rev 0.4 |
|---|---|---|---|
| 1 | k1, 2:39 AM | The FET symbol carried the datasheet and description of a different, 12 V part. "you actually do need the 30V to do 24V triggers" | Fixed. The fitted part was already the 30 V CSD17381F4; its schematic fields now say so, and a check compares the rating with the 24 V it switches |
| 2 | k1, 2:41 AM | The XB6042 protector could stay as an unfitted part with a resistor bypass | Done: U7, R22, C18 not fitted; R23 (0R) fitted |
| 3 | k1, 2:44 AM | The MSPM0 UART has IrDA, better than a home-made modulation | IR_TX is already on a UART transmit pin (PA10). Not confirmed for the G3519; firmware item |
| 4 | shopkeeper, 2:43 AM | IR sends at least four codes: ready, hit, alarm, battery low | Firmware item; recorded in [flashing.md](flashing.md) |
| 5 | k1, 2:55 AM | Pin headers and loose wires are a poor link; use rigid-flex, or a flex with DF40 connectors | Not done. The link went from 8 wires to 4 and board B became optional |
| 6 | shopkeeper, 3:20 AM | Any link has to run inside the body, through the slot | Four thin wires through the body window. No connector has to pass through it |
| 7 | k1, 3:45 and 4:17 AM | Put all the charging on the MCU board; "very little justification for a dedicated PCB" for what is left | Done for board A. Board B kept as an option, at shopkeeper's and the owner's request |
| 8 | shopkeeper, 4:16 AM | Not changing the battery now; LEDs are fine if wide-angle with some on each side | Two right-angle LEDs fire out of the left and right edges |
| 9 | k1, 5:01 AM | 0.6 mm is an exotic thickness; use 0.8 or 1.0 mm | Already 0.8 mm on both |
| 10 | shopkeeper, 5:11 AM | Wants 100 % assembly by JLC; dislikes even soldering the battery | Board A needs only the two cell wires. Board B needs four more, which is one reason it is optional |
| 11 | shopkeeper, 12:42 PM | Back to the two-board mule; leave the back board off if everything fits on the sensor side; battery clip in a printed back shell; IR LEDs on the front board, front and back, at the edges | Done, with one difference: the inner-face LEDs fire sideways, not backward (backward looks into the body) |
| 12 | Dan Mills, 1:31 PM | A DXF with outline, mounting holes and magnetometer centres | Added in `hardware/docs/mech/` |
| 13 | shopkeeper, 1:46 PM | `probe mule v201`; "mechanically, this mule design is final" | Boards redrawn to it. Board A's tab is 0.75 mm shorter; resistors near it moved |
| 14 | k1, 4:00 PM | Remaining changes are small: unify capacitor and resistor values to remove BOM lines | 1 uF merged into 2.2 uF, 47k into 10k. The BOM is still 24 lines because two parts were added |
| 15 | k1, 6:24 PM | A fitted flex is probably beyond Claude's layout ability | Agreed; not attempted. See [limitations.md](limitations.md) |
| 16 | Dan Mills, 1:34 PM | "I don't like Claude for this sort of electronics" | See [limitations.md](limitations.md) |

## One board or two

k1 argued for one board with LEDs on wires. Shopkeeper settled on the two-board mule with the back board left off
if it is not needed. Rev 0.4 does both: board A is complete, and board B is a simple add-on.

What board B still buys on a test mule:

- IR coverage of the wedge directly behind the probe.
- A wired output, so the trigger can be tested against a controller before any IR receiver exists.

What it costs: four hand-soldered wires and a second board in the panel. If the wired output turns out to be the
only reason anyone fits it, it should move to board A and board B should go.

## What earlier write-ups got wrong, found this round

1. **A part described as something else.** The BOM said CSD17381F4 (30 V) while the schematic symbol's description
   and datasheet link were for the CSD13380F3 (12 V). Two files in the same revision disagreed. k1 found it.
2. **The round 2 log stopped at 2:33 AM.** k1 wrote three more messages by 2:41 AM (the FET, the protector
   option, "I think I am probably satisfied with this"). Rev 0.3 removed the protector outright when he had
   already softened that to "keep it, not fitted".
3. **The periodic Discord check was reported as working.** Every scheduled run failed, because a scheduled run
   cannot be given permission to look at the Discord window. Nothing was read between 2:36 AM and the manual
   read for this revision.
4. **"Datasheet minimum capacitance: PASS" was weaker than it read.** The check added nominal values. A 6.3 V
   capacitor on a 4 to 5 V net delivers well under its printed value.

## Slips caught by the checks while making rev 0.4

- After merging 1 uF into 2.2 uF, the new derating check flagged the USB input capacitor: a 2.2 uF 6.3 V part at
  5 V is likely under the charger's 1 uF minimum. It is now 10 uF (a value already on the BOM).
- The first routing of the protector parts shorted two nets under the MCU; the rule check caught it and the parts
  were moved.
- A resistor for the left LED was placed 0.1 mm from a Tag-Connect hole; moved.

## Checks added

Board A works with board B absent; either/or parts are not both fitted; FET rating against the switched voltage;
schematic fields name the fitted part; IR pulse current against the cell and the hold-up capacitors; capacitors
above half their rated voltage; outline, holes and sensor positions against the Fusion model; side-firing LEDs
point out of the edge.

# Round 4: shopkeeper's answers of 2026-12-02 and rev 0.5

| Said | Rev 0.5 |
|---|---|
| "no rear board" | Board B removed; its files are archived |
| LEDs "on the lower outer edge on the front, AND the back of the pcb", "4 total", "wide angle" | Four 0603 wide-angle IR LEDs at the left and right edges above the lower screws, two per face |
| "the magnet is sized and sensors positioned for the spensor specs" | Sensor positions unchanged; the field model agrees within its error ([simulation.md](simulation.md)) |
| "mechanical cad can go public" | The probe model is in `cad/` |
| "there is no cover for the front side mule board. its just open" | Nothing changed for a cover |
| "logo should be enig, board black" (earlier) | The wordmark is now copper under a mask opening in the fabrication files |
