# Future work

## Before the first build

- Write rev 0.2 firmware (see [flashing.md](flashing.md)).
- Work through [pre-order-checklist.md](pre-order-checklist.md).
- Get a new JLCPCB quote: 6 layers, two probes per panel, new parts. The $300 quote on file is for rev 0.1.
- Decide the board finish and whether the gold wordmark goes into the fabrication files.
- Choose a license.

## From the review, not yet done

- **BQ25190** as a single charger / regulator / protector, as k1 proposed. Needs: its default rail states confirmed
  from the register map so the MCU powers up unconfigured, a 0.4 mm-pitch ball fan-out, and I2C set-up code.
- **SPI magnetometers.** k1 prefers SPI for speed and no pull-ups; the MLX90394 is I2C-only. Revisit if latency
  measurements say so.
- **Bring serial or debug pins to the Tag-Connect** (pad 6 is free) for logging without a debugger.
- **Gate the battery-sense divider** or drop it.
- **Radio.** Skipped on purpose. If phone diagnostics become interesting, the nRF52840 variant in
  `hardware/archive/rev0.2-nrf52840/` is a starting point.

## Carried over from rev 0.1

- Analog Hall sensor plus comparator for a faster trigger path (Dan Mills).
- IR receiver board and the code format (hit, alarm, low battery, ready).
- ESD protection on external connections.
- Shrink to the final size once the test mule proves the concept; this is where the remaining low-power work
  (BQ25190, smaller MCU package) pays off.
- Cost reduction: single-sided assembly, hand-soldering board B, larger batches.
