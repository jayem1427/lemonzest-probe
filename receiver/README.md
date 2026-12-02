# IR receiver

**Status: plan only.** No receiver has been bought, drawn or built. Part numbers below are from memory and must
be checked against current datasheets before ordering.

The probe sends bursts of 38 kHz infrared light. Something on the machine has to see them and switch the
controller's probe input. Nothing off the shelf does the whole job, because the code format is ours. But every
piece of it can be bought, so the first receiver should be assembled from modules, and a custom board should
wait until the code format has been proven with it.

## What the receiver has to do

| Need | Detail |
|---|---|
| See the probe from any spindle angle | The probe has LEDs forward and to both sides; one or two sensors, placed high in the enclosure |
| Turn 38 kHz bursts into a logic signal | A standard IR receiver module does this and rejects room light |
| Decode the code | Count bursts: 1 = hit, 2 = ready, 3 = battery low, 4 = alarm (placeholder format, see below) |
| Drive the controller | Probe inputs are 5 to 24 V, usually switched to ground. Needs an isolated or open-drain output |
| Fail safe | If the probe goes quiet or reports an alarm, the machine should stop, not carry on |
| Add little timing spread | A fixed delay calibrates out; spread does not. 0.1 ms at 100 mm/min is 0.17 um |

## Path 1: off-the-shelf parts (do this first)

| Block | Buy | Notes |
|---|---|---|
| IR sensor | A 38 kHz receiver module on a breakout (Vishay TSOP38238 or TSOP4838 family; many hobby breakouts carry one) | Output goes low while a burst is present. Runs from 3.3 or 5 V |
| Decoder | Any small microcontroller board with a timer capture input | A LaunchPad for the MSPM0 keeps one toolchain for probe and receiver |
| Output | An optocoupler or open-drain transistor module rated for 24 V | Matches the wired test output of the probe (J2) |
| Power | 5 V from a USB supply, or a 24 V to 5 V module from the machine supply | |

This is a bench build on a breadboard or a strip of protoboard in a box. It answers the questions that decide
the custom board: does the light reach the sensor from every angle, how much does the timing spread, and does
the code format work.

Known limits of these sensor modules: they need about 10 carrier cycles before the output moves (about 0.3 ms
at 38 kHz), the delay varies by a few cycles, and their gain control can suppress a signal that repeats too
often. The probe's bursts are 23 cycles, which is inside what they accept. Measure the spread; do not assume it.

## Path 2: custom receiver board (groundwork)

Draw this only after path 1 has run. The outline below is a starting specification, not a design.

```
IR sensor 1 --+
IR sensor 2 --+--> MCU (timer capture) --> isolated output 1: PROBE (touching)
                    |                  --> isolated output 2: ERROR (alarm, battery low, link lost)
24 V in --> 3.3 V   +--> LEDs: power, link, touch, error
```

| Item | Starting choice | Why |
|---|---|---|
| Sensors | Two 38 kHz receiver modules on leads or small daughter boards | Two viewing positions; the board itself can sit outside the enclosure |
| MCU | Smallest MSPM0 that has two capture inputs | Same toolchain and SWD pads as the probe |
| Outputs | Two optocouplers, open collector, 30 V | Works with 5, 12 and 24 V inputs and keeps machine ground off the logic |
| Supply | 9 to 30 V in, reverse-polarity protected, to 3.3 V | Runs from the machine's 24 V |
| Connector | Pluggable screw terminal: V+, 0 V, PROBE, ERROR, common | What a machine builder expects |
| Programming | Tag-Connect TC2030, as on the probe | One cable for both |
| Board | 2 layers, about 30 x 50 mm, four mounting holes, parts on one side | Cheap, hand-solderable, no fine pitch |
| Options to leave pads for | Input from a second receiver board; a learn or pairing button | |

The repo's board tools (`hardware/tools/gen_sch.py` and the checks) can be reused for it. A third KiCad project
`hardware/receiver/` is the place for it.

## The code format is not settled

The firmware's format is a placeholder with two known weaknesses:

- **A hit cannot be told from the start of a longer code until the code has ended.** One burst means hit and two
  mean ready, so a decoder has to wait about 1.2 ms to be sure a second burst is not coming. A fixed wait is
  acceptable, but it is better to make the hit code the only one that can be recognised from its first burst.
- **A lost burst changes the meaning.** If one of two bursts is missed, "ready" reads as "hit".

k1 suggested the IrDA mode of the MCU's UART, which sends bytes with a start bit and can carry a checksum. That
needs a different kind of receiver (an IrDA transceiver, not a 38 kHz module). Decide between the two before
drawing the custom board. This is a question for k1 and shopkeeper.

## Open points

1. Where the receiver can be mounted in the machine, and how far it is from the probe.
2. Which controller input it drives (voltage, active level), and whether a second input is free for ERROR.
3. Burst code or IrDA bytes.
4. What the receiver should do when it has heard nothing for a while. The probe sleeps after 2 minutes, so
   silence is normal; "link lost" needs a keep-alive from the probe, which costs battery.
