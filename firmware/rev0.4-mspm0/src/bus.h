// Software I2C (three separate buses) and software SPI (accelerometer).
// Software because the charger bus is on PA9 / PA11, which are both SCL-only for the hardware I2C,
// and one code path for all three buses is easier to check. About 200 kHz at 32 MHz.
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t sda, scl;        // port A bit masks
    uint8_t cm_sda, cm_scl;   // IOMUX indexes
} i2c_bus_t;

extern const i2c_bus_t BUS_MAG1, BUS_MAG2, BUS_BQ;

void i2c_init(const i2c_bus_t *b);                 // both lines released (pulled up externally)
void i2c_park_low(const i2c_bus_t *b);             // both lines driven low: for a bus whose pull-up rail is off
bool i2c_write(const i2c_bus_t *b, uint8_t addr, uint8_t reg, uint8_t val);
bool i2c_read(const i2c_bus_t *b, uint8_t addr, uint8_t reg, uint8_t *buf, uint8_t n);

void spi_init(void);
void spi_write(uint8_t reg, uint8_t val);
uint8_t spi_read(uint8_t reg);
