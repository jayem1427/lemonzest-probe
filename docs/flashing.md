# Building and flashing the firmware

The firmware lives in `firmware/` (PlatformIO project, Arduino framework for STM32).
A prebuilt image is in `firmware/release/`. It compiles; it has **not** been run on hardware yet.

## What you need

- A USB-C data cable.
- One of: PlatformIO (builds and flashes), `dfu-util`, or STM32CubeProgrammer.
- Windows only: the STM32 bootloader needs the WinUSB driver. Installing STM32CubeProgrammer adds it; otherwise use Zadig and pick "STM32 BOOTLOADER" -> WinUSB.

## Putting the board into bootloader mode

The STM32L412 has a USB bootloader in ROM, so no programmer is needed.

| Situation | How to enter the bootloader |
|---|---|
| Brand-new board (empty chip) | Just plug in USB. An empty STM32L4 starts its bootloader by itself. If it does not appear, use the next row. |
| Firmware already running | Open the serial port and send `dfu`. The board reboots into the bootloader. |
| Firmware is broken | Bridge the **BOOT0** and **3V3** test pads with tweezers while plugging in USB. They sit next to each other on the inner face of board A, lower left of the sensors (TP4 and TP5). This needs the board off the probe. |

In bootloader mode the board shows up as "STM32 BOOTLOADER" / "DFU in FS Mode" (USB ID 0483:DF11). Board A needs 3.3 V, which comes from board B, so the two boards must be linked and a battery or USB power present.

## Option 1 - PlatformIO (build + flash)

```powershell
python -m pip install --user platformio
```

```powershell
python -m platformio run -d firmware -t upload
```

The first build downloads the compiler (several hundred MB). `platformio.ini` pins the platform and framework versions that were used for the tested build.

## Option 2 - dfu-util with the prebuilt image

```powershell
dfu-util -a 0 -s 0x08000000:leave -D firmware/release/lemonzest-probe-0.1.0.bin
```

## Option 3 - STM32CubeProgrammer

Choose USB, Connect, open `firmware/release/lemonzest-probe-0.1.0.bin`, start address `0x08000000`, Download, then disconnect and replug.

## Option 4 - SWD (ST-Link or similar)

Test pads on the inner face of board A: SWDIO (TP1), SWCLK (TP2), NRST (TP3), 3V3 (TP5), GND (TP6).
SWD also allows debugging; in `platformio.ini` set `upload_protocol = stlink`.

## Checking it worked

1. After flashing, all three status LEDs light for about 0.3 s (lamp test), then the green LED gives a short blink every 2 s.
2. The board appears as a USB serial port ("LemonZest Probe"). Open it with any terminal, or:

```powershell
python -m platformio device monitor -d firmware
```

3. Type `status`. You should see `sensors=ok accel=ok`.

| Symptom | Likely cause |
|---|---|
| Red and green blink together | A magnetometer is not answering on SPI (soldering, or sensor supply). |
| `accel=FAIL` | Accelerometer not answering; the probe still works but will not wake on motion. |
| No serial port | Cable is charge-only, or firmware not running: re-enter the bootloader and flash again. |
| Bootloader not listed | Missing WinUSB driver (Windows), or board A has no 3.3 V. |

## Firmware layout

| File | Purpose |
|---|---|
| `src/config.h` | Pin map and default settings |
| `src/mlx90393.h` | Magnetometer driver (SPI) |
| `src/clock.cpp` | Clock setup without crystals (HSI16 core, HSI48 trimmed from USB) |
| `src/main.cpp` | Trigger logic, zeroing, LEDs, IR, sleep/wake, USB commands |
