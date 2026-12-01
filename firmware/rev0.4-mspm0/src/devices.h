// The three chips the MCU talks to: BQ25155 charger, MLX90394 magnetometers, LIS2DW12 accelerometer.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "bus.h"

// BQ25155 (charger, power path, sensor rail, battery ADC)
bool bq_begin(void);                 // true if the chip answers with the BQ25155 device ID
bool bq_sensor_rail(bool on);        // LS/LDO output that powers both magnetometers and their pull-ups
int32_t bq_battery_mv(void);         // -1 on a bus error; takes about 100 ms
bool bq_usb_present(void);
void bq_low_power(void);             // /LP low: 0.46 uA mode, no I2C until bq_begin() again

// MLX90394
bool mlx_begin(const i2c_bus_t *b);              // reset, check the company ID, set the range
bool mlx_start(const i2c_bus_t *b);              // start one X/Y/Z conversion
int mlx_poll(const i2c_bus_t *b, int16_t xyz[3]); // 1 = new data in xyz, 0 = not ready, -1 = bus error

// LIS2DW12 (motion wake only)
bool acc_begin(void);                // true if WHO_AM_I matches; sets up the latched wake-up interrupt
void acc_clear(void);                // clear a latched interrupt
