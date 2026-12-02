# Firmware for the probe board, rev 0.4 and rev 0.5 (MSPM0G3519)

**Status: compiles, links and passes a simulated run. It has never run on a real board.**

Plain C on TI's device headers, no RTOS, about 4.5 kB of flash. Version 0.4.1.

## What it does

- Switches on the sensor rail through the BQ25155, starts both MLX90394 magnetometers and takes a zero.
- Reads both sensors at the same instant, over and over, and triggers when the **difference** between them moves
  by more than the threshold. A field that reaches both sensors equally (a nearby motor, the earth) cancels.
- On a trigger: wired output first, then the blue LED, then the IR code. The zero follows slow drift at rest.
- Sends four IR codes (shopkeeper's list): ready, hit, alarm, battery low. See "IR codes" below.
- Zero button: short press takes a new zero, a 2 second hold sleeps.
- Sleeps after 2 minutes with no touch, press or motion: sensor rail off, charger in its 0.46 uA mode, MCU in
  SHUTDOWN. Motion (the accelerometer) wakes it. Waking is a reset, so it starts from the top and re-zeros.
- Reads the cell voltage from the charger every 30 s and sends the battery-low code under 3.4 V.
- White LED at start-up: 1 blink = all good, 2 = charger silent, 3 = accelerometer silent, 4 = magnetometers silent.

Every number is in `src/config.h` and is a starting value, not a tuned one.

## What was checked, and how

| Check | Result | What it does not prove |
|---|---|---|
| Builds with `-Wall -Wextra -Werror` against TI's headers for the G3519 | pass | that the register use is right |
| `tools/check_pins.py`: pin map equals the board netlist | 19 nets match | that the netlist equals the copper (the board checks cover that) |
| Pin functions looked up in TI's `mspm0g351x.h` | see "Findings" | |
| `tools/sim.py`: the compiled binary on an emulated CPU with simulated chips on the pins | 18 checks pass | that the real chips behave like the models |
| The same simulation on a deliberately broken copy (difference changed to sum; sleep guard removed) | 6 checks fail, as they should | |

The simulation runs four sessions: a normal one (zero, touch, a common-mode field, an over-travel, a re-zero, a
sensor that stops answering, sleep by button), a wake from shutdown with a low cell and an idle timeout, one
with the accelerometer missing, and one with the charger silent. It checks the IR code sequence, that the
wired output rises for the two touches and not for the common-mode field, that the IR LEDs are never on longer
than 20 us at a time (measured: 8.4 us, 0.05 % duty over the session), that no LED or bus pin is ever driven
high, and the pin states at the moment of shutdown.

The chip models were written from the same register maps as the firmware, so an error shared by both is not
caught. Interrupts are not emulated. Nothing here replaces a first power-up on the bench.

## Findings while writing it

- **The charger's I2C pins cannot use the hardware I2C.** PA9 and PA11 are both clock-only pins for I2C0 on this
  chip. The firmware uses software I2C on all three buses (about 200 kHz). The sensor buses (PA0/PA1,
  PA15/PA16), UART0 TX on PA10 and SPI0 on PA4/PA5/PA6 do reach the hardware peripherals.
- **The zero button cannot wake the probe.** It is on PA18, the ROM bootloader's invoke pin, and waking from
  SHUTDOWN is a reset. A button held during that reset would start the bootloader instead of the firmware, so
  only motion wakes it, and the firmware waits for the button to be released before it sleeps.
- **The charger watchdog is switched off.** Left on, the BQ25155 restores its defaults after 50 s without bus
  traffic, and the default has the sensor rail on. Whether that timer runs in the charger's low-power mode was
  not confirmed, so it is disabled.
- **Two IR codes sent back to back merged into one** (hit + alarm read as five bursts). The simulation caught
  it; codes are now kept 5 ms apart.
- **If the accelerometer does not answer, the firmware refuses to sleep**, because nothing could wake it.

## Changed in 0.4.1 (from reading the MLX90394 datasheet, rev 004)

- **CTRL2 was written with bit 3 cleared.** That bit selects where the chip's interrupt function goes; cleared,
  it is the SCL pin. 0.4.0 cleared it by accident when it set the range. 0.4.1 keeps it set (INTB pin).
- **The filter is now set, to the fastest setting** (`MLX_FILTER` in `config.h`). 0.4.0 left the chip default,
  about 6.5 ms per sample; it is now about 1.7 ms. See [../../docs/simulation.md](../../docs/simulation.md).
- **Past full scale the chip's data is not valid** and it sets a flag per axis in STAT2. 0.4.1 reads the flags
  and holds a flagged axis at full scale with its last good sign. The simulated run does not drive a sensor
  past full scale, so this path is not exercised.

## IR codes (placeholder)

A code is N bursts of 38 kHz carrier, 0.6 ms on and 0.6 ms off: 1 = hit, 2 = ready (also sent on release and
after a zero), 3 = battery low, 4 = alarm (over-travel or a sensor fault). No receiver exists yet, so this
format is only a stand-in. k1's suggestion of the UART's IrDA mode on PA10 is not used.

## Not done

- Never run on hardware. Register use for the BQ25155 battery reading (start-conversion bit) is from the
  datasheet and has no second source.
- The trigger threshold is above the datasheet noise by calculation only; it has not met a real sensor.
- Awake current is not optimised: the MCU runs at 32 MHz and polls continuously.
- Settings are compile-time only. There is no serial console; the debug port is SWD.
- Charge current, charge voltage and the charger's limits are left at the BQ25155 defaults.

## Building

Needs `arm-none-eabi-gcc` and a checkout of [TI's MSPM0 SDK](https://github.com/TexasInstruments/mspm0-sdk)
(only `source/ti/devices`, `source/ti/driverlib` and `source/third_party/CMSIS/Core/Include` are used).

```
MSPM0_SDK=/path/to/mspm0-sdk ./build.sh      # -> build/probe.elf, probe.hex, probe.bin
python tools/check_pins.py
pip install unicorn && python tools/sim.py   # about 2 minutes
```

`release/lemonzest-probe-0.4.1.hex` is the build these checks ran on. Flashing: [../../docs/flashing.md](../../docs/flashing.md).

| File | Contents |
|---|---|
| `src/board.h` | pin map and pin helpers |
| `src/config.h` | thresholds, IR timing, sleep and battery settings |
| `src/bus.c` | software I2C and SPI |
| `src/devices.c` | BQ25155, MLX90394, LIS2DW12 |
| `src/trigger.c` | the trigger decision (no hardware access) |
| `src/main.c` | start-up, main loop, IR, sleep |
| `tools/sim.py` | emulated CPU and simulated board |
| `tools/check_pins.py` | pin map against the netlist |
