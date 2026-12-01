#include "bus.h"
#include "board.h"

const i2c_bus_t BUS_MAG1 = {M_SDA1, M_SCL1, CM_SDA1, CM_SCL1};
const i2c_bus_t BUS_MAG2 = {M_SDA2, M_SCL2, CM_SDA2, CM_SCL2};
const i2c_bus_t BUS_BQ = {M_BQ_SDA, M_BQ_SCL, CM_BQ_SDA, CM_BQ_SCL};

#define TQ() DL_Common_delayCycles(24)  // a quarter of a bit

void i2c_init(const i2c_bus_t *b) {
    pin_open_drain(b->cm_sda, b->sda);
    pin_open_drain(b->cm_scl, b->scl);
}

void i2c_park_low(const i2c_bus_t *b) {
    pin_low(b->sda);
    pin_low(b->scl);
}

// Release SCL and wait for it to rise (a device may hold it low). False if it never does.
static bool scl_high(const i2c_bus_t *b) {
    pin_release(b->scl);
    for (uint32_t i = 0; i < 2000; i++) {
        if (pin_read(b->scl)) return true;
        TQ();
    }
    return false;
}

static bool start(const i2c_bus_t *b) {
    pin_release(b->sda);
    TQ();
    if (!scl_high(b)) return false;
    TQ();
    if (!pin_read(b->sda)) return false;  // something is holding the data line
    pin_low(b->sda);
    TQ();
    pin_low(b->scl);
    return true;
}

static void stop(const i2c_bus_t *b) {
    pin_low(b->sda);
    TQ();
    scl_high(b);
    TQ();
    pin_release(b->sda);
    TQ();
}

// Send one byte; true if the device acknowledged it.
static bool put(const i2c_bus_t *b, uint8_t v) {
    for (uint8_t i = 0; i < 8; i++, v <<= 1) {
        if (v & 0x80) pin_release(b->sda); else pin_low(b->sda);
        TQ();
        if (!scl_high(b)) return false;
        TQ();
        pin_low(b->scl);
    }
    pin_release(b->sda);
    TQ();
    if (!scl_high(b)) return false;
    bool ack = !pin_read(b->sda);
    TQ();
    pin_low(b->scl);
    return ack;
}

static uint8_t get(const i2c_bus_t *b, bool ack) {
    uint8_t v = 0;
    pin_release(b->sda);
    for (uint8_t i = 0; i < 8; i++) {
        TQ();
        scl_high(b);
        v = (uint8_t)((v << 1) | (pin_read(b->sda) ? 1U : 0U));
        TQ();
        pin_low(b->scl);
    }
    if (ack) pin_low(b->sda);
    TQ();
    scl_high(b);
    TQ();
    pin_low(b->scl);
    pin_release(b->sda);
    return v;
}

bool i2c_write(const i2c_bus_t *b, uint8_t addr, uint8_t reg, uint8_t val) {
    bool ok = start(b) && put(b, (uint8_t)(addr << 1)) && put(b, reg) && put(b, val);
    stop(b);
    return ok;
}

bool i2c_read(const i2c_bus_t *b, uint8_t addr, uint8_t reg, uint8_t *buf, uint8_t n) {
    bool ok = start(b) && put(b, (uint8_t)(addr << 1)) && put(b, reg);
    if (ok) {
        pin_release(b->sda);   // repeated start
        TQ();
        ok = start(b) && put(b, (uint8_t)((addr << 1) | 1U));
    }
    if (ok) {
        for (uint8_t i = 0; i < n; i++) buf[i] = get(b, i + 1U < n);
    }
    stop(b);
    return ok;
}

// ---- SPI mode 3 (clock idles high, data sampled on the rising edge), MSB first ----------------
void spi_init(void) {
    pin_output(CM_ACC_CS, M_ACC_CS, true);
    pin_output(CM_SCK, M_SCK, true);
    pin_output(CM_MOSI, M_MOSI, false);
    pin_input(CM_MISO, M_MISO, DL_GPIO_RESISTOR_NONE);
}

static uint8_t xfer(uint8_t out) {
    uint8_t in = 0;
    for (uint8_t i = 0; i < 8; i++, out <<= 1) {
        pin_set(M_SCK, false);
        pin_set(M_MOSI, (out & 0x80) != 0);
        TQ();
        pin_set(M_SCK, true);
        in = (uint8_t)((in << 1) | (pin_read(M_MISO) ? 1U : 0U));
        TQ();
    }
    return in;
}

void spi_write(uint8_t reg, uint8_t val) {
    pin_set(M_ACC_CS, false);
    xfer(reg & 0x7F);
    xfer(val);
    pin_set(M_ACC_CS, true);
}

uint8_t spi_read(uint8_t reg) {
    pin_set(M_ACC_CS, false);
    xfer(reg | 0x80);
    uint8_t v = xfer(0);
    pin_set(M_ACC_CS, true);
    return v;
}
