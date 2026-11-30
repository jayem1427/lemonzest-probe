# Future work

## Before the first build

- Write rev 0.3 firmware (see [flashing.md](flashing.md)).
- Work through [pre-order-checklist.md](pre-order-checklist.md), starting with the LED question for k1.
- Get a new JLCPCB quote: 6 layers, via-in-pad, two probes per panel, new parts. The $300 quote on file is rev 0.1.
- Update the Fusion model: `probe v218` still shows the rev 0.2 boards.
- Decide the board finish and whether the gold wordmark goes into the fabrication files.
- Choose a license.

## From the reviews, not yet done

- **BGA MSPM0** (k1, "big big if"): 0.35 mm pitch with NRST, PA1 and PA5 one row in. Left for the shrunk version.
- **SPI magnetometers.** k1 prefers SPI; the MLX90394 is I2C-only.
- **Wider power tracks** and a hand-tidied layout around the BQ25155.
- **Serial or debug pins on a connector.** Tag-Connect pad 6 now carries the charger's /MR.
- **Radio.** Skipped on purpose; the nRF52840 variant is in `hardware/archive/rev0.2-nrf52840/`.

## Carried over

- Analog Hall sensor plus comparator for a faster trigger path (Dan Mills).
- IR receiver board and the code format (hit, alarm, low battery, ready).
- ESD protection on external connections.
- Shrink to the final size once the test mule proves the concept.
- Cost reduction: board B now has six parts and could be hand-soldered; larger batches.
