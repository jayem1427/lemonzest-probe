# Future work

## Before the first order

- Tie the MLX90393 N/C pins to ground in the next layout (datasheet recommendation).
- Confirm the USB-C part and its edge offset; confirm IR LED part and footprint.
- Decide the board A finish (avoid ENIG next to the sensors) and whether to source a 0.6 mm 4-layer board.
- Human review of both layouts: the routing is autorouted and has not been inspected trace by trace. Check USB D+/D- length and pairing, return paths under the sensors, and decoupling placement at the MCU.
- Add a license once agreed with shopkeeper.

## Firmware (v0.1.0 exists, compiled but never run on hardware)

Done in `firmware/`: sensor driver, differential trigger with drift tracking, zero button, over-travel alarm, NPN output, LEDs, sleep and motion wake, USB commands, settings in flash, jump to the USB bootloader.

Still to do:
- First run on hardware and fixes that follows from it (test plan stages 2 - 3).
- Synchronous start of both sensors through the shared TRIG pin (today they are started one SPI command apart).
- Faster sampling: burst mode or single-axis mode once the sensitive axis is known.
- Temperature compensation using the sensors' temperature channel and the (A - B) / (A + B) ratio.
- Thresholds in microns after the sensitivity is measured.
- A real IR protocol (the current bursts are a placeholder) and the receiver.
- Smarter wake logic: ignore tool-magazine motion as discussed in the channel.
- Low-battery warning and a fuel estimate.

## Electronics, next revision

- **Faster trigger path** (Dan Mills): analog Hall sensors with a comparator for the trigger edge, keeping the MLX90393 pair for calibration and over-travel.
- **IR link**: choose carrier and coding, design the receiver, add a second emitter orientation if coverage is poor.
- **Charging without a cable**: contacts or coupling at the tool magazine or dock, as discussed in the channel.
- **Power path**: let USB power the MCU directly so the charger can terminate properly.
- **Protection sized for the cell**: a protector with a current limit suited to 35 mAh.
- **USB ESD protection** on D+/D-.
- **Magnetic shielding**: test a mu-metal or mild-steel patch behind the sensors; the outer face is kept clear for it.
- **Battery connector** instead of soldered leads, if a swappable pack is wanted.

## Mechanical integration

- These boards overhang the 23 mm body on purpose (test bed). The real version needs both boards inside the shell: smaller outlines, 0201 parts or a rigid-flex wrap, as discussed in the channel.
- Front screw seating for the 0.8 mm board A.
- A light pipe or window for the status and IR LEDs in the shell.
- Strain relief for the eight link wires.

## Documentation

- Test log from the test plan, with raw data.
- Assembly guide with photos once a unit is built.
- Receiver-side wiring for LinuxCNC / the machine controller.
