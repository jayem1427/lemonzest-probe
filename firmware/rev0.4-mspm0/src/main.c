// LemonZest touch probe firmware for board A rev 0.4 (MSPM0G3519).
// Reads the two MLX90394 magnetometers that straddle the piston magnet, triggers on a change in their
// DIFFERENCE (a stray field common to both cancels), drives the wired output and the IR LEDs, sleeps when
// idle and wakes on motion. STATUS: compiles and links; never run on hardware.
#include "board.h"
#include "config.h"
#include "devices.h"
#include "trigger.h"

static volatile uint32_t ms_ticks;
void SysTick_Handler(void) { ms_ticks++; }
static uint32_t millis(void) { return ms_ticks; }
static void delay_ms(uint32_t ms) { for (uint32_t t0 = millis(); millis() - t0 < ms;) {} }

static trig_t trig;
static bool charger_ok, sensors_ok, acc_ok, battery_low;
static uint32_t last_activity, last_battery, button_since;
static bool button_was;

// LEDs sit between PMID and the pin: drive low for on, leave the pin open for off (never drive it high).
static void led(uint32_t mask, bool on) { if (on) pin_low(mask); else pin_release(mask); }

// Send an IR code: n bursts of carrier. Blocks for about n x 1.2 ms. The LEDs are never left on.
// Two codes are kept IR_CODE_GAP_MS apart so a receiver cannot count them as one.
static void ir_send(uint8_t n) {
    static uint32_t last_end;
    static bool sent;
    while (sent && millis() - last_end < IR_CODE_GAP_MS) {}
    for (uint8_t b = 0; b < n; b++) {
        for (uint8_t i = 0; i < IR_BURST_CYCLES; i++) {
            pin_set(M_IR_TX, true);
            delay_us(IR_CARRIER_ON_US);
            pin_set(M_IR_TX, false);
            delay_us(IR_CARRIER_OFF_US);
        }
        delay_us(600);
    }
    last_end = millis();
    sent = true;
}

static void set_triggered(bool on) {
    pin_set(M_TRIG_OUT, on);   // the wired output first: everything below is slower
    led(M_LED_1, on);
    ir_send(on ? IR_CODE_HIT : IR_CODE_READY);
    last_activity = millis();
}

// Power the sensor rail and start both magnetometers.
static bool sensors_begin(void) {
    if (charger_ok && !bq_sensor_rail(true)) return false;   // the rail is on by default if the charger is mute
    delay_ms(5);
    pin_input(CM_MAG1_INT, M_MAG1_INT, DL_GPIO_RESISTOR_NONE);
    pin_input(CM_MAG2_INT, M_MAG2_INT, DL_GPIO_RESISTOR_NONE);
    bool a = mlx_begin(&BUS_MAG1), b = mlx_begin(&BUS_MAG2);
    return a && b;
}

// One reading from each sensor, taken at the same time. Nothing else runs meanwhile, so no IR pulse overlaps it.
static bool sample(int16_t a[3], int16_t b[3]) {
    if (!mlx_start(&BUS_MAG1) || !mlx_start(&BUS_MAG2)) return false;
    bool got_a = false, got_b = false;
    for (uint32_t t0 = millis(); millis() - t0 < MLX_TIMEOUT_MS;) {
        if (!got_a) { int r = mlx_poll(&BUS_MAG1, a); if (r < 0) return false; got_a = r > 0; }
        if (!got_b) { int r = mlx_poll(&BUS_MAG2, b); if (r < 0) return false; got_b = r > 0; }
        if (got_a && got_b) return true;
    }
    return false;
}

// Shut everything down and stop. Waking is a reset: execution restarts at main().
static void go_to_sleep(void) {
    if (!acc_ok) return;       // motion is the only wake source; without it the probe would never wake
    pin_set(M_IR_TX, false);
    pin_set(M_TRIG_OUT, false);
    led(M_LED_1, false);
    led(M_LED_2, false);
    // Sensor rail off. Its pull-ups go with it, so hold those bus lines low and disconnect the interrupt pins.
    i2c_park_low(&BUS_MAG1);
    i2c_park_low(&BUS_MAG2);
    pin_unused(CM_MAG1_INT, M_MAG1_INT);
    pin_unused(CM_MAG2_INT, M_MAG2_INT);
    if (charger_ok) bq_sensor_rail(false);
    bq_low_power();
    acc_clear();
    DL_GPIO_initDigitalInputFeatures(CM_ACC_INT1, DL_GPIO_INVERSION_DISABLE, DL_GPIO_RESISTOR_PULL_DOWN,
                                     DL_GPIO_HYSTERESIS_DISABLE, DL_GPIO_WAKEUP_ON_1);
    // The button is not a wake source: it is the bootloader invoke pin, and waking is a reset.
    pin_input(CM_BTN_ZERO, M_BTN_ZERO, DL_GPIO_RESISTOR_NONE);
    DL_SYSCTL_setPowerPolicySHUTDOWN();
    for (;;) __WFI();
}

static void blink(uint32_t mask, uint8_t n) {
    for (uint8_t i = 0; i < n; i++) { led(mask, true); delay_ms(60); led(mask, false); delay_ms(140); }
}

static void check_battery(void) {
    last_battery = millis();
    if (!charger_ok) return;
    int32_t mv = bq_battery_mv();
    battery_low = mv >= 0 && mv < BATTERY_LOW_MV && !bq_usb_present();
    if (battery_low) { ir_send(IR_CODE_BATTERY); blink(M_LED_1, 2); }
}

static void check_button(void) {
    bool down = pin_read(M_BTN_ZERO);
    if (down && !button_was) button_since = millis();
    if (down && millis() - button_since >= BUTTON_HOLD_MS) {
        blink(M_LED_2, 3);
        while (pin_read(M_BTN_ZERO)) {}   // sleeping with the button down could start the bootloader on wake
        go_to_sleep();
        button_since = millis();          // only reached if sleep was refused
    }
    if (!down && button_was) { trig_zero(&trig); last_activity = millis(); }   // short press: re-zero
    button_was = down;
}

int main(void) {
    bool woke = DL_SYSCTL_getResetCause() == DL_SYSCTL_RESET_CAUSE_BOR_WAKE_FROM_SHUTDOWN;
    DL_GPIO_reset(GPIOA);
    DL_GPIO_enablePower(GPIOA);
    DL_Common_delayCycles(16);

    pin_output(CM_IR_TX, M_IR_TX, false);       // IR off before anything else
    pin_output(CM_TRIG_OUT, M_TRIG_OUT, false);
    DL_GPIO_clearPins(GPIOA, M_LED_1 | M_LED_2);
    DL_GPIO_initDigitalOutput(CM_LED_1);        // outputs stay disabled until led(..., true)
    DL_GPIO_initDigitalOutput(CM_LED_2);
    pin_input(CM_BTN_ZERO, M_BTN_ZERO, DL_GPIO_RESISTOR_NONE);            // 100k pull-down on the board
    pin_input(CM_ACC_INT1, M_ACC_INT1, DL_GPIO_RESISTOR_PULL_DOWN);
    if (woke) DL_SYSCTL_releaseShutdownIO();    // pins were frozen in their sleep state until now
    SysTick_Config(CPU_HZ / 1000U);

    charger_ok = bq_begin();
    acc_ok = acc_begin();
    sensors_ok = sensors_begin();
    // Start-up report on the white LED: 1 blink = all good, 2 = charger, 3 = accelerometer, 4 = magnetometers.
    blink(M_LED_2, !sensors_ok ? 4 : !acc_ok ? 3 : !charger_ok ? 2 : 1);

    trig_zero(&trig);
    last_activity = millis();
    check_battery();

    for (;;) {
        int16_t a[3], b[3];
        if (sensors_ok && sample(a, b)) {
            unsigned ev = trig_sample(&trig, a, b);
            if (ev & TRIG_EV_HIT) set_triggered(true);
            if (ev & TRIG_EV_RELEASE) set_triggered(false);
            if (ev & TRIG_EV_ALARM) ir_send(IR_CODE_ALARM);
            if ((ev & TRIG_EV_ZEROED) && !(ev & TRIG_EV_RELEASE)) { ir_send(IR_CODE_READY); blink(M_LED_2, 1); }
        } else {
            // A sensor stopped answering: release the output, raise the alarm, and try to bring both back.
            if (trig.triggered) { trig.triggered = false; set_triggered(false); }
            ir_send(IR_CODE_ALARM);
            blink(M_LED_2, 4);
            delay_ms(500);
            sensors_ok = sensors_begin();
            if (sensors_ok) trig_zero(&trig);
        }
        check_button();
        if (acc_ok && pin_read(M_ACC_INT1)) { acc_clear(); last_activity = millis(); }
        if (millis() - last_battery >= BATTERY_CHECK_MS && !trig.triggered) check_battery();
        if (millis() - last_activity >= SLEEP_AFTER_MS && !trig.triggered) go_to_sleep();
    }
}
