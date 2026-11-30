// Pin map and tunable defaults for sensor board A (see docs/design-notes.md).
#pragma once
#include <Arduino.h>

// SPI bus (shared by both magnetometers and the accelerometer)
#define PIN_SCK        PA5
#define PIN_MISO       PA6
#define PIN_MOSI       PA7
#define PIN_MAG1_CS    PA4
#define PIN_MAG2_CS    PB0
#define PIN_ACC_CS     PB1
#define PIN_MAG1_INT   PA0   // data ready, sensor 1 (lower, on the tab)
#define PIN_MAG2_INT   PB3   // data ready, sensor 2 (upper)
#define PIN_MAG_TRIG   PA3   // shared INT/TRIG pin of both sensors (unused by default, held low)
#define PIN_ACC_INT1   PA2   // accelerometer motion interrupt (wake)

#define PIN_BTN_ZERO   PA8   // to GND when pressed
#define PIN_LED_R      PC14  // low = on
#define PIN_LED_G      PC15  // low = on
#define PIN_LED_B      PA15  // status LED on board B, low = on
#define PIN_IR_TX      PB6   // high = IR LEDs on (both boards)
#define PIN_TRIG_OUT   PB7   // high = NPN output on board B pulls its line low
#define PIN_VBAT_SENSE PA1   // battery / 2
#define PIN_VBUS_DET   PA9   // USB 5 V / 2
#define PIN_CHG_STAT   PA10  // charger STAT through 100k: low while charging

// Magnetometer setup. Starting values - tune them in test-plan stage 3.
#define MLX_GAIN_SEL   0     // lowest gain: the magnet is only ~0.6 mm away
#define MLX_RES        1     // resolution setting for X, Y and Z
#define MLX_DIG_FILT   2     // conversion time = 67 + 64 * 2^OSR * (2 + 2^DIG_FILT) us per axis
#define MLX_OSR        0

// Trigger defaults (raw sensor counts; all changeable over USB and saved with "save")
#define DEF_THRESHOLD      60    // trigger when the differential change exceeds this
#define DEF_OVERTRAVEL     6000  // alarm when it exceeds this
#define DEF_ON_SAMPLES     1     // consecutive samples above threshold to trigger
#define DEF_OFF_SAMPLES    3     // consecutive samples below half threshold to release
#define ZERO_SAMPLES       64    // samples averaged for a zero
#define BASELINE_SHIFT     9     // drift tracking: baseline moves 1/2^N of the error per sample at rest

// Power
#define SLEEP_AFTER_MS     120000UL  // sleep after this long without a touch, button press or motion
#define ACC_WAKE_THRESHOLD 8         // x 16 mg, motion needed to wake
