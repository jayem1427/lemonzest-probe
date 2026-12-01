# Firmware and flashing - rev 0.4

Firmware 0.4.0 is in [`firmware/rev0.4-mspm0/`](../firmware/rev0.4-mspm0/README.md). It compiles for the
MSPM0G3519 and passes a run on an emulated CPU with simulated chips, but **it has never run on a real board**.
The rev 0.1 firmware (`firmware/rev0.1-stm32/`) is for the STM32L412 and will not run on this board.

## What the firmware does

| Area | Rev 0.4 |
|---|---|
| MCU | MSPM0G3519 (or G3507), TI MSPM0 SDK or a Rust HAL; no USB |
| Charger | BQ25155 at I2C 0x6B on PA9 (SDA) / PA11 (SCL), by software I2C: both pins are clock-only for the hardware I2C. BQ_LP (PA7) is driven high 2 ms before the first transfer |
| Sensor power | on by default; switch it with the BQ25155 EN_LS_LDO bit. Do not drive the sensor bus pins high while it is off |
| Magnetometers | MLX90394, address 0x10, one bus each (PA0/PA1 and PA16/PA15) |
| Accelerometer | LIS2DW12 on SPI (CS on PA14, interrupt on PA17) |
| Status LEDs | LED_1 (PA21, blue), LED_2 (PA22, white): drive low for on, leave the pin open for off |
| IR and trigger | IR_TX (PA10) and TRIG_OUT (PA8) are active-high FET gates. IR_TX switches every IR LED (about 0.5 A in total): pulse only, never hold it high |
| IR codes | four: hit, ready, battery low, alarm, sent as 1 to 4 bursts of 38 kHz carrier (a placeholder; there is no receiver yet). k1's IrDA suggestion is not used; UART0 TX does reach PA10 |
| Battery voltage | read from the BQ25155 ADC; there is no divider |
| Sleep | sensor rail off, BQ_LP low, MCU in SHUTDOWN, wake on motion (PA17) only. The button (PA18) is the bootloader invoke pin and waking is a reset, so it is not a wake source |
| Watchdog | the BQ25155 restores its defaults after 50 s without bus traffic, and the default has the sensor rail on. The firmware switches this watchdog off |

## Flashing

Programming is over SWD through the six Tag-Connect pads on the inner face of board A (J3):

| Pad | Signal |
|---|---|
| 1 | VDD (1.8 V) |
| 2 | SWDIO |
| 3 | NRST |
| 4 | SWCLK |
| 5 | GND |
| 6 | BQ25155 /MR (short to pad 5 to wake from ship mode; carries cell voltage through 125k) |

- Cable: Tag-Connect TC2030-IDC-NL (the no-legs version; hold it in place while flashing).
- Probe: any SWD probe that works at 1.8 V - TI XDS110, a J-Link, or a Pico debug probe with a level shifter.
- The pads are on the inner face, so flash board A before it is screwed to the probe.
- The board needs power to be flashed: connect the cell or USB first.

Fallback: the MSPM0 ROM serial bootloader, entered by holding the zero button through a reset, uses PA10 / PA11.
Those pins drive the IR LEDs and the charger clock and are not on a connector, so this is an emergency route only.
