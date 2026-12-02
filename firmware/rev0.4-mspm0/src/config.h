// Tunable values. Every number here is a starting point that has not been tried on hardware.
#pragma once

#define FW_VERSION "0.4.1"

// Trigger (raw magnetometer counts; high range is about 1.5 uT per count)
#define THRESHOLD       60    // trigger when the differential change exceeds this
#define OVERTRAVEL      6000  // alarm when it exceeds this
#define ON_SAMPLES      1     // consecutive samples above the threshold to trigger
#define OFF_SAMPLES     3     // consecutive samples below half the threshold to release
#define ZERO_SAMPLES    64    // samples averaged for a zero
#define BASELINE_SHIFT  9     // at rest the baseline follows 1/2^N of the error per sample

// Magnetometer: CTRL2 CONFIG field. 1 = high range (+/-50 mT), low noise.
#define MLX_CONFIG      1
// Digital filter 0-7 for all three axes. 0 is the fastest (about 1.7 ms per sample); each step up divides the
// noise by 1.4 and roughly doubles the time. See sim/trigger_noise.py. The chip's reset value is 4 (Z: 5).
#define MLX_FILTER      0
#define MLX_TIMEOUT_MS  20    // a single conversion must finish within this

// IR codes: this many 38 kHz bursts, 600 us on and 600 us off. Placeholder until a receiver exists.
#define IR_CODE_HIT      1
#define IR_CODE_READY    2
#define IR_CODE_BATTERY  3
#define IR_CODE_ALARM    4
#define IR_CARRIER_ON_US  8   // LEDs draw about 0.5 A while on; keep the duty near one third
#define IR_CARRIER_OFF_US 17
#define IR_BURST_CYCLES   23
#define IR_CODE_GAP_MS    5   // silence between two codes

// Power
#define SLEEP_AFTER_MS      120000UL  // sleep after this long with no touch, button press or motion
#define BUTTON_HOLD_MS      2000UL    // hold the zero button this long to sleep now
#define BATTERY_CHECK_MS    30000UL
#define BATTERY_LOW_MV      3400
#define ACC_WAKE_THRESHOLD  2         // x 31 mg at +/-2 g
