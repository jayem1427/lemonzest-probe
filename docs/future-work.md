# Next steps and future work

## Next steps, in order

1. ~~Rev 0.5 of the board~~ **Done 2026-12-02**: one board, four wide-angle IR LEDs front and back, wired test
   output on the board, gold wordmark in the fabrication files ([design-notes.md](design-notes.md)).
2. **Bench set of evaluation boards** running the firmware (MCU LaunchPad, charger module, two magnetometer
   breakouts, accelerometer breakout). It tests what simulation cannot: register use, pin functions, real noise.
3. **Off-the-shelf IR receiver** on the bench with that set ([../receiver/README.md](../receiver/README.md)), and
   settle the code format.
4. **Board review by a person** who lays out boards for a living ([limitations.md](limitations.md)).
5. **New JLCPCB quote** for rev 0.5 (black solder mask, ENIG). The $300 quote on file is rev 0.1.
6. **Order boards**, then follow [test-plan.md](test-plan.md).
7. **Custom receiver board**, once the off-the-shelf one has shown what it needs to be.

Also open: a license.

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
