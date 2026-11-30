# Future work

## Before the first order

- Verify the MLX90393 symbol pinout against the datasheet (drawn from memory).
- Confirm the USB-C part and its edge offset; confirm IR LED part and footprint.
- Decide the board A finish (avoid ENIG next to the sensors) and whether to source a 0.6 mm 4-layer board.
- Human review of both layouts: the routing is autorouted and has not been inspected trace by trace. Check USB D+/D- length and pairing, return paths under the sensors, and decoupling placement at the MCU.
- Add a license once agreed with shopkeeper.

## Firmware (nothing exists yet)

- Board support: clocks (HSI48 + CRS for USB), SPI, EXTI, stop-mode wake from the accelerometer.
- MLX90393 driver: burst or triggered single-axis mode, both sensors started from the shared TRIG line.
- Trigger logic: ratio (A - B) / (A + B), baseline tracking, threshold with hysteresis, debounce, over-travel alarm from the third axis.
- "Zero" button: re-baseline on demand.
- Outputs: NPN line for the wired test, then a coded IR frame.
- USB: DFU update, plus a CDC stream of raw sensor data for the Stage 3 measurements.
- Power: sleep policy, "ignore magazine motion" filter discussed in the channel, low-battery indication.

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
