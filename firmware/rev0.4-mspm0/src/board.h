// Pin map of board A rev 0.4 (MSPM0G3519, VQFN-32). Every signal is on port A.
// tools/check_pins.py compares the PIN() lines with the netlist in hardware/tools/gen_sch.py.
#pragma once
#include <ti/devices/msp/msp.h>
#include <ti/driverlib/dl_common.h>
#include <ti/driverlib/dl_gpio.h>
#include <ti/driverlib/m0p/dl_sysctl.h>

// PIN(net, port bit, IOMUX index). The IOMUX index of each PAx is from TI's mspm0g351x.h.
#define PIN_LIST(PIN)          \
    PIN(SDA1, 0, IOMUX_PINCM1)     /* lower magnetometer U2 */ \
    PIN(SCL1, 1, IOMUX_PINCM2)     \
    PIN(MISO, 4, IOMUX_PINCM9)     /* accelerometer SPI */ \
    PIN(MOSI, 5, IOMUX_PINCM10)    \
    PIN(SCK, 6, IOMUX_PINCM11)     \
    PIN(BQ_LP, 7, IOMUX_PINCM14)   /* high = charger I2C usable on battery */ \
    PIN(TRIG_OUT, 8, IOMUX_PINCM19) /* high = wired output pulls low (board B) */ \
    PIN(BQ_SDA, 9, IOMUX_PINCM20)  \
    PIN(IR_TX, 10, IOMUX_PINCM21)  /* high = every IR LED on, about 0.5 A */ \
    PIN(BQ_SCL, 11, IOMUX_PINCM22) \
    PIN(MAG1_INT, 12, IOMUX_PINCM34) \
    PIN(MAG2_INT, 13, IOMUX_PINCM35) \
    PIN(ACC_CS, 14, IOMUX_PINCM36) \
    PIN(SCL2, 15, IOMUX_PINCM37)   /* upper magnetometer U3 */ \
    PIN(SDA2, 16, IOMUX_PINCM38)   \
    PIN(ACC_INT1, 17, IOMUX_PINCM39) /* high = motion; wakes the MCU from shutdown */ \
    PIN(BTN_ZERO, 18, IOMUX_PINCM40) /* high = pressed; also the ROM bootloader invoke pin */ \
    PIN(LED_1, 21, IOMUX_PINCM46)  /* blue, low = on, open = off */ \
    PIN(LED_2, 22, IOMUX_PINCM47)  /* white, low = on, open = off */

#define PIN_ENUM(net, bit, cm) M_##net = (1UL << (bit)), CM_##net = (cm),
enum { PIN_LIST(PIN_ENUM) };

#define CPU_HZ 32000000UL  // SYSOSC after reset; the firmware does not change the clock
#define delay_us(us) DL_Common_delayCycles((uint32_t)(us) * (CPU_HZ / 1000000UL))

// Pin modes. An "open-drain" pin is driven low by enabling its output and released by disabling it.
static inline void pin_output(uint32_t cm, uint32_t mask, bool high) {
    if (high) DL_GPIO_setPins(GPIOA, mask); else DL_GPIO_clearPins(GPIOA, mask);
    DL_GPIO_initDigitalOutput(cm);
    DL_GPIO_enableOutput(GPIOA, mask);
}
static inline void pin_open_drain(uint32_t cm, uint32_t mask) {
    DL_GPIO_disableOutput(GPIOA, mask);
    DL_GPIO_clearPins(GPIOA, mask);
    IOMUX->SECCFG.PINCM[cm] = IOMUX_PINCM_PC_CONNECTED | IOMUX_PINCM_INENA_ENABLE | 1U;
}
static inline void pin_input(uint32_t cm, uint32_t mask, DL_GPIO_RESISTOR pull) {
    DL_GPIO_disableOutput(GPIOA, mask);
    DL_GPIO_initDigitalInputFeatures(cm, DL_GPIO_INVERSION_DISABLE, pull, DL_GPIO_HYSTERESIS_DISABLE,
                                     DL_GPIO_WAKEUP_DISABLE);
}
static inline void pin_unused(uint32_t cm, uint32_t mask) {
    DL_GPIO_disableOutput(GPIOA, mask);
    IOMUX->SECCFG.PINCM[cm] = 0;
}
static inline void pin_low(uint32_t mask) { DL_GPIO_enableOutput(GPIOA, mask); }    // open-drain pins
static inline void pin_release(uint32_t mask) { DL_GPIO_disableOutput(GPIOA, mask); }
static inline void pin_set(uint32_t mask, bool high) {
    if (high) DL_GPIO_setPins(GPIOA, mask); else DL_GPIO_clearPins(GPIOA, mask);
}
static inline bool pin_read(uint32_t mask) { return DL_GPIO_readPins(GPIOA, mask) != 0; }
