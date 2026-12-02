# Next steps and future work

## Next steps, in order

1. **Get the open questions answered** (shopkeeper and k1): the list is at the top of
   [pre-order-checklist.md](pre-order-checklist.md).
2. **Look up three datasheet facts the simulations turned up** ([simulation.md](simulation.md)): what the
   MLX90394 reports past full scale, the BQ25155 cell-undervoltage level and delay, and the LIR1040's internal
   resistance.
3. **Decide on the magnet.** The model puts the sensors at 75 % of range at rest and past it after 0.4 mm of
   lift. A smaller magnet or a larger gap may be wanted before boards are made. This is shopkeeper's call.
4. **Bench set of evaluation boards** running the firmware (MCU LaunchPad, charger module, two magnetometer
   breakouts, accelerometer breakout). It tests what simulation cannot: register use, pin functions, sensor
   noise.
5. **Off-the-shelf IR receiver** on the bench with that set ([../receiver/README.md](../receiver/README.md)), and
   settle the code format.
6. **Board review by a person** who lays out boards for a living, or a redo from the netlist and the DXF
   ([limitations.md](limitations.md)).
7. **New JLCPCB quote** for rev 0.4.1. The $300 quote on file is rev 0.1.
8. **Order boards**, then follow [test-plan.md](test-plan.md).
9. **Custom receiver board**, once the off-the-shelf one has shown what it needs to be.

Also open: board B ([board-b-decision.md](board-b-decision.md)), the board finish and whether the gold wordmark
goes into the fabrication files, and a license.

## The board-to-board connection

Rev 0.4 uses four soldered wires because nothing better could be designed with confidence. What k1 proposed,
for whoever takes it on:

- **A flex with DF40 connectors**: DF40C-10DS on each board, a small flex with two DF40C-10DP, a screw beside each
  connector. JLCPCB makes the flex but not 4-to-6-layer rigid-flex.
- **Vertical flat-cable connectors facing each other** across the body window with a short stiffened flex and no
  bend.
- **Real rigid-flex** from another fab, with a slot in the body so no connector has to be threaded through.

Shopkeeper's constraints for any of them: it runs inside the body, and JLCPCB assembles everything.

## From the reviews, not yet done

- **BGA MSPM0** (k1, "big big if"): 0.35 mm pitch with NRST, PA1 and PA5 one row in. Left for the shrunk version.
- **SPI magnetometers.** k1 prefers SPI; the MLX90394 is I2C-only.
- **Wider power tracks** and a hand-tidied layout around the BQ25155.
- **Capacitor voltage ratings** raised where the DC-bias loss matters.
- **Serial or debug pins on a connector.** Tag-Connect pad 6 carries the charger's /MR.
- **Radio.** Skipped on purpose; the nRF52840 variant is in `hardware/archive/rev0.2-nrf52840/`.

## Carried over

- Analog Hall sensor plus comparator for a faster trigger path (Dan Mills).
- A charging method for the final probe, which has no room for USB-C (Dan Mills: light, or induction).
- ESD protection on external connections.
- A console or a settings path that does not need a rebuild.
- Shrink to the final size once the test mule proves the concept.
