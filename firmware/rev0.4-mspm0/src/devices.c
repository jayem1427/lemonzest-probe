#include "devices.h"
#include "board.h"
#include "config.h"

// ---- BQ25155 ---------------------------------------------------------------------------------
// Register addresses and bits as in the Linux driver drivers/power/supply/bq2515x_charger.c.
#define BQ_ADDR          0x6B
#define BQ_STAT0         0x00
#define BQ_CHARGERCTRL0  0x17
#define BQ_LDOCTRL       0x1D
#define BQ_ADCCTRL0      0x40
#define BQ_ADC_VBAT_M    0x42
#define BQ_ADC_READ_EN   0x58
#define BQ_DEVICE_ID     0x6F
#define BQ_ID_BQ25155    0x35
#define BQ_VIN_GOOD      0x01   // STAT0
#define BQ_WD_DISABLE    0x10   // CHARGERCTRL0
#define BQ_EN_LS_LDO     0x80   // LDOCTRL
#define BQ_ADC_START     0x20   // ADCCTRL0 ADC_CONV_START: from the datasheet, not confirmed by the Linux driver
#define BQ_EN_VBAT_READ  0x08   // ADC_READ_EN

static bool bq_update(uint8_t reg, uint8_t mask, uint8_t val) {
    uint8_t v;
    if (!i2c_read(&BUS_BQ, BQ_ADDR, reg, &v, 1)) return false;
    return i2c_write(&BUS_BQ, BQ_ADDR, reg, (uint8_t)((v & ~mask) | (val & mask)));
}

bool bq_begin(void) {
    pin_output(CM_BQ_LP, M_BQ_LP, true);
    i2c_init(&BUS_BQ);
    delay_us(2000);
    uint8_t id = 0;
    if (!i2c_read(&BUS_BQ, BQ_ADDR, BQ_DEVICE_ID, &id, 1) || id != BQ_ID_BQ25155) return false;
    // Without this the charger restores its defaults after 50 s of bus silence, which would switch the
    // sensor rail back on while the MCU sleeps.
    return bq_update(BQ_CHARGERCTRL0, BQ_WD_DISABLE, BQ_WD_DISABLE);
}

bool bq_sensor_rail(bool on) {
    if (!bq_update(BQ_LDOCTRL, BQ_EN_LS_LDO, on ? BQ_EN_LS_LDO : 0)) return false;
    uint8_t v = 0;
    return i2c_read(&BUS_BQ, BQ_ADDR, BQ_LDOCTRL, &v, 1) && ((v & BQ_EN_LS_LDO) != 0) == on;
}

int32_t bq_battery_mv(void) {
    uint8_t b[2];
    if (!i2c_write(&BUS_BQ, BQ_ADDR, BQ_ADC_READ_EN, BQ_EN_VBAT_READ)) return -1;
    if (!bq_update(BQ_ADCCTRL0, BQ_ADC_START, BQ_ADC_START)) return -1;
    delay_us(100000);
    if (!i2c_read(&BUS_BQ, BQ_ADDR, BQ_ADC_VBAT_M, b, 2)) return -1;
    return (int32_t)((((uint32_t)b[0] << 8) | b[1]) * 6000UL >> 16);   // full scale is 6 V
}

bool bq_usb_present(void) {
    uint8_t v = 0;
    return i2c_read(&BUS_BQ, BQ_ADDR, BQ_STAT0, &v, 1) && (v & BQ_VIN_GOOD);
}

void bq_low_power(void) { pin_set(M_BQ_LP, false); }

// ---- MLX90394 --------------------------------------------------------------------------------
// Register map as in Zephyr's drivers/sensor/melexis/mlx90394/mlx90394_reg.h.
#define MLX_ADDR      0x10
#define MLX_STAT1     0x00   // followed by XL XH YL YH ZL ZH STAT2
#define MLX_CID       0x0A
#define MLX_CTRL1     0x0E
#define MLX_CTRL2     0x0F
#define MLX_RST       0x11
#define MLX_CTRL3     0x14
#define MLX_CTRL4     0x15
#define MLX_CID_VALUE 0x94
#define MLX_RST_VALUE 0x06
#define MLX_DRDY      0x01
#define MLX_SINGLE_XYZ 0x71  // CTRL1: X, Y, Z enabled, single-measurement mode

bool mlx_begin(const i2c_bus_t *b) {
    i2c_init(b);
    uint8_t id = 0;
    if (!i2c_write(b, MLX_ADDR, MLX_RST, MLX_RST_VALUE)) return false;
    delay_us(5000);
    if (!i2c_read(b, MLX_ADDR, MLX_CID, &id, 1) || id != MLX_CID_VALUE) return false;
    // CTRL2 bit 3 stays set (interrupt function on INTB, not on SCL). CTRL3: OSR on, X/Y filter, temperature
    // filter at its reset value. CTRL4: reserved bits 7 and 4 stay set, Z filter.
    return i2c_write(b, MLX_ADDR, MLX_CTRL2, (uint8_t)((MLX_CONFIG << 6) | 0x08)) &&
           i2c_write(b, MLX_ADDR, MLX_CTRL3, (uint8_t)(0xC0 | (MLX_FILTER << 3) | 0x01)) &&
           i2c_write(b, MLX_ADDR, MLX_CTRL4, (uint8_t)(0x90 | MLX_FILTER));
}

bool mlx_start(const i2c_bus_t *b) { return i2c_write(b, MLX_ADDR, MLX_CTRL1, MLX_SINGLE_XYZ); }

int mlx_poll(const i2c_bus_t *b, int16_t xyz[3]) {
    uint8_t d[8];
    if (!i2c_read(b, MLX_ADDR, MLX_STAT1, d, 8)) return -1;
    if (!(d[0] & MLX_DRDY)) return 0;
    // STAT2 bits 0-2 flag an axis past full scale; its data is then not valid. Hold it at full scale with the
    // sign it had on the last good reading, so an over-travel keeps reading as large.
    static int16_t last[2][3];
    int16_t *keep = last[b == &BUS_MAG1 ? 0 : 1];
    for (uint8_t i = 0; i < 3; i++) {
        if (d[7] & (1u << i)) xyz[i] = keep[i] < 0 ? -32767 : 32767;
        else keep[i] = xyz[i] = (int16_t)((uint16_t)d[1 + 2 * i] | ((uint16_t)d[2 + 2 * i] << 8));
    }
    return 1;
}

// ---- LIS2DW12 --------------------------------------------------------------------------------
#define ACC_WHO_AM_I     0x0F   // reads 0x44
#define ACC_CTRL1        0x20
#define ACC_CTRL3        0x22
#define ACC_CTRL4_INT1   0x23
#define ACC_CTRL6        0x25
#define ACC_WAKE_UP_THS  0x34
#define ACC_WAKE_UP_DUR  0x35
#define ACC_ALL_INT_SRC  0x3B
#define ACC_CTRL7        0x3F

bool acc_begin(void) {
    spi_init();
    if (spi_read(ACC_WHO_AM_I) != 0x44) return false;
    spi_write(ACC_CTRL1, 0x20);                 // 12.5 Hz, low-power mode 1
    spi_write(ACC_CTRL6, 0x00);                 // +/-2 g
    spi_write(ACC_CTRL3, 0x10);                 // latched interrupt, active high, push-pull
    spi_write(ACC_WAKE_UP_THS, ACC_WAKE_THRESHOLD & 0x3F);
    spi_write(ACC_WAKE_UP_DUR, 0x00);
    spi_write(ACC_CTRL4_INT1, 0x20);            // wake-up event on INT1
    spi_write(ACC_CTRL7, 0x20);                 // interrupts enabled
    acc_clear();
    return true;
}

void acc_clear(void) { (void)spi_read(ACC_ALL_INT_SRC); }
