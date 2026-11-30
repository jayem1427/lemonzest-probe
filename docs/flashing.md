# Firmware and flashing - rev 0.2

**There is no firmware for rev 0.2 yet.** The rev 0.1 firmware (`firmware/rev0.1-stm32/`) was written for the
STM32L412 and the MLX90393 and will not run on this board. It is kept as a reference for the trigger logic
(two-sensor difference, threshold and hysteresis, baseline tracking, zero button, over-travel, sleep and wake).

## What the new firmware has to do differently

| Area | Rev 0.1 | Rev 0.2 |
|---|---|---|
| MCU | STM32L412, Arduino core, USB serial | MSPM0G3519 (or G3507), TI MSPM0 SDK or a Rust HAL; no USB |
| Magnetometers | MLX90393 on shared SPI | MLX90394 on I2C, address 0x10, one bus each (PA0/PA1 and PA16/PA15) |
| Sensor power | always on | drive MAG_PWR (PA11) high, wait for start-up, then talk to the sensors |
| Accelerometer | LIS2DH12 on SPI | LIS2DW12 on SPI (CS on PA14, interrupt on PA17) |
| Outputs | LEDs sink into the pin | LED_R, LED_G, LED_B, IR_TX, TRIG_OUT are active-high FET gates |
| Settings and logs | USB serial commands | none on the board; use the debugger (RTT) or add a UART on spare pins |
| Sleep | stop mode, accelerometer wake | SHUTDOWN mode, wake on PA17 (accelerometer) or PA18 (button) |

## Flashing

Programming is over SWD through the six Tag-Connect pads on the inner face of board A (J3):

| Pad | Signal |
|---|---|
| 1 | VDD (1.8 V) |
| 2 | SWDIO |
| 3 | NRST |
| 4 | SWCLK |
| 5 | GND |
| 6 | not connected |

- Cable: Tag-Connect TC2030-IDC-NL (the no-legs version; hold it in place while flashing).
- Probe: any SWD probe that works at 1.8 V - TI XDS110, a J-Link, or a Raspberry Pi Pico running debugprobe
  firmware with a level shifter, since the Pico's pins are 3.3 V.
- The pads are on the inner face, so flash board A before it is screwed to the probe.

Fallback: the MSPM0 has a ROM serial bootloader. Holding the zero button through a reset enters it on
PA10 (TX) / PA11 (RX). Those pins also drive the IR LEDs and the sensor supply, and are not brought out to a
connector, so this is an emergency route only.
