# Future work

## Before the first build

- Get answers to the five questions at the top of [pre-order-checklist.md](pre-order-checklist.md).
- Have someone who lays out boards for a living review board A, or redo it from the netlist and the DXF
  (see [limitations.md](limitations.md)).
- Move R24 clear of the screw head on board A and re-route (a FAIL in the logic checks).
- Run the rev 0.4 firmware on a real board; so far it has only run in simulation (see [flashing.md](flashing.md)).
- Get a new JLCPCB quote: 6 layers, via-in-pad, two probes per panel, new parts. The $300 quote on file is rev 0.1.
- Settle board B: it collides with the printed battery shell in `probe mule v201`.
- Decide the board finish and whether the gold wordmark goes into the fabrication files.
- Choose a license.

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

- **Decide whether board B survives.** If the wired output is the only reason to fit it, move the output to
  board A and drop the board.
- **BGA MSPM0** (k1, "big big if"): 0.35 mm pitch with NRST, PA1 and PA5 one row in. Left for the shrunk version.
- **SPI magnetometers.** k1 prefers SPI; the MLX90394 is I2C-only.
- **Wider power tracks** and a hand-tidied layout around the BQ25155.
- **Capacitor voltage ratings** raised where the DC-bias loss matters.
- **Serial or debug pins on a connector.** Tag-Connect pad 6 carries the charger's /MR.
- **Radio.** Skipped on purpose; the nRF52840 variant is in `hardware/archive/rev0.2-nrf52840/`.

## Carried over

- Analog Hall sensor plus comparator for a faster trigger path (Dan Mills).
- IR receiver board and the code format (ready, hit, alarm, battery low).
- A charging method for the final probe, which has no room for USB-C (Dan Mills: light, or induction).
- ESD protection on external connections.
- Shrink to the final size once the test mule proves the concept.
