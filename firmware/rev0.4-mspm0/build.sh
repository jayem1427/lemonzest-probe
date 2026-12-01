#!/usr/bin/env bash
# Build the rev 0.4 firmware with arm-none-eabi-gcc and TI's MSPM0 SDK (device headers, startup, linker script).
# usage: MSPM0_SDK=/path/to/mspm0-sdk [GCC=/path/to/bin/arm-none-eabi-] ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${MSPM0_SDK:?set MSPM0_SDK to a checkout of github.com/TexasInstruments/mspm0-sdk}"
GCC="${GCC:-arm-none-eabi-}"
DEV=m0p
SRC="$MSPM0_SDK/source"
OUT=build
mkdir -p "$OUT"
FLAGS="-mcpu=cortex-m0plus -mthumb -Os -g -ffunction-sections -fdata-sections -Wall -Wextra -Werror -std=c11
  -D__MSPM0G3519__ -I$SRC -I$SRC/third_party/CMSIS/Core/Include -Isrc"
"${GCC}gcc" $FLAGS \
  src/main.c src/bus.c src/devices.c src/trigger.c \
  "$SRC/ti/driverlib/dl_common.c" \
  "$SRC/ti/devices/msp/$DEV/startup_system_files/gcc/startup_mspm0g351x_gcc.c" \
  -T "$SRC/ti/devices/msp/$DEV/linker_files/gcc/mspm0g3519.lds" \
  -nostartfiles --specs=nano.specs --specs=nosys.specs -Wl,--gc-sections -Wl,-Map="$OUT/probe.map" \
  -o "$OUT/probe.elf"
"${GCC}objcopy" -O ihex "$OUT/probe.elf" "$OUT/probe.hex"
"${GCC}objcopy" -O binary "$OUT/probe.elf" "$OUT/probe.bin"
"${GCC}size" "$OUT/probe.elf"
