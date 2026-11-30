// LemonZest touch probe firmware - sensor board A.
// Reads two MLX90393 magnetometers that straddle the piston magnet, triggers on a change in their
// DIFFERENCE (so stray fields common to both cancel), drives the wired NPN output, LEDs and IR,
// sleeps on inactivity and wakes on motion. Configured over USB serial (type "help").
// STATUS: compiles; not yet run on hardware.
#include <Arduino.h>
#include <SPI.h>
#include <EEPROM.h>
#include <STM32LowPower.h>
#include "config.h"
#include "mlx90393.h"

#define FW_VERSION "0.1.0"
#define DFU_MAGIC 0xB007B007UL

// ---- jump to the ROM USB bootloader ("dfu" command) -------------------------------------------
// The request survives a reset in RTC backup register 0 and is acted on before anything else starts.
__attribute__((constructor(101))) static void bootloaderCheck() {
  __HAL_RCC_PWR_CLK_ENABLE();
  HAL_PWR_EnableBkUpAccess();
  if (TAMP->BKP0R == DFU_MAGIC) {
    TAMP->BKP0R = 0;
    const uint32_t *rom = (const uint32_t *)0x1FFF0000UL;
    __set_MSP(rom[0]);
    ((void (*)(void))rom[1])();
    while (true) {}
  }
}

static void enterBootloader() {
  __HAL_RCC_PWR_CLK_ENABLE();
  HAL_PWR_EnableBkUpAccess();
  TAMP->BKP0R = DFU_MAGIC;
  SerialUSB.println("rebooting into USB bootloader");
  SerialUSB.flush();
  delay(100);
  NVIC_SystemReset();
}

// ---- settings ---------------------------------------------------------------------------------
struct Settings {
  uint32_t magic;
  uint16_t threshold;
  uint16_t overtravel;
  uint8_t onSamples;
  uint8_t offSamples;
  uint8_t irEnabled;
  uint8_t reserved;
};
static const uint32_t SETTINGS_MAGIC = 0x4C5A5031UL;  // "LZP1"
static Settings cfg;

static void defaults() {
  cfg = {SETTINGS_MAGIC, DEF_THRESHOLD, DEF_OVERTRAVEL, DEF_ON_SAMPLES, DEF_OFF_SAMPLES, 1, 0};
}

// ---- state ------------------------------------------------------------------------------------
static Mlx90393 magA(PIN_MAG1_CS), magB(PIN_MAG2_CS);
static bool sensorsOk = false, accOk = false;
static int16_t rawA[3], rawB[3];
static int32_t baseA[3], baseB[3];   // baselines, scaled by 2^BASELINE_SHIFT
static uint32_t metric = 0;          // size of the differential change, raw counts
static bool triggered = false, overtravel = false, streaming = false;
static uint8_t onCount = 0, offCount = 0;
static uint16_t zeroLeft = 0;
static int32_t zeroSumA[3], zeroSumB[3];
static uint32_t lastActivity = 0, sampleCount = 0, sampleErrors = 0, lastSampleUs = 0, periodUs = 0;

// ---- small helpers ----------------------------------------------------------------------------
static inline void led(uint32_t pin, bool on) { digitalWrite(pin, on ? LOW : HIGH); }

static uint32_t isqrt64(uint64_t v) {
  uint64_t r = 0, bit = 1ULL << 62;
  while (bit > v) bit >>= 2;
  while (bit) {
    if (v >= r + bit) { v -= r + bit; r = (r >> 1) + bit; } else { r >>= 1; }
    bit >>= 2;
  }
  return (uint32_t)r;
}

// Placeholder IR signalling: n bursts of 38 kHz carrier, 600 us on / 600 us off.
// 1 burst = touch, 2 = release, 4 = over-travel alarm. To be replaced by a coded protocol.
static void irBursts(uint8_t n) {
  if (!cfg.irEnabled) return;
  for (uint8_t b = 0; b < n; b++) {
    for (uint8_t i = 0; i < 23; i++) {
      digitalWrite(PIN_IR_TX, HIGH);
      delayMicroseconds(9);
      digitalWrite(PIN_IR_TX, LOW);
      delayMicroseconds(13);
    }
    delayMicroseconds(600);
  }
}

static float readVdd() {
  return __LL_ADC_CALC_VREFANALOG_VOLTAGE(analogRead(AVREF), LL_ADC_RESOLUTION_12B) / 1000.0f;
}

static float readBattery() { return analogRead(PIN_VBAT_SENSE) * readVdd() * 2.0f / 4095.0f; }

static bool usbPowered() { return digitalRead(PIN_VBUS_DET) == HIGH; }

// ---- accelerometer (LIS2DH12): only used as a motion wake-up source -----------------------------
static void accWrite(uint8_t reg, uint8_t val) {
  SPI.beginTransaction(SPISettings(2000000, MSBFIRST, SPI_MODE3));
  digitalWrite(PIN_ACC_CS, LOW);
  SPI.transfer(reg & 0x3F);
  SPI.transfer(val);
  digitalWrite(PIN_ACC_CS, HIGH);
  SPI.endTransaction();
}

static uint8_t accRead(uint8_t reg) {
  SPI.beginTransaction(SPISettings(2000000, MSBFIRST, SPI_MODE3));
  digitalWrite(PIN_ACC_CS, LOW);
  SPI.transfer(0x80 | (reg & 0x3F));
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(PIN_ACC_CS, HIGH);
  SPI.endTransaction();
  return v;
}

static bool accBegin() {
  pinMode(PIN_ACC_CS, OUTPUT);
  digitalWrite(PIN_ACC_CS, HIGH);
  if (accRead(0x0F) != 0x33) return false;  // WHO_AM_I
  accWrite(0x20, 0x3F);                     // CTRL_REG1: 25 Hz, low-power mode, X/Y/Z on
  accWrite(0x21, 0x01);                     // CTRL_REG2: high-pass filter on interrupt 1 (ignores gravity)
  accWrite(0x22, 0x40);                     // CTRL_REG3: interrupt 1 activity on the INT1 pin
  accWrite(0x23, 0x00);                     // CTRL_REG4: +/-2 g
  accWrite(0x24, 0x00);                     // CTRL_REG5: not latched
  accWrite(0x32, ACC_WAKE_THRESHOLD);       // INT1_THS
  accWrite(0x33, 0x00);                     // INT1_DURATION
  (void)accRead(0x26);                      // REFERENCE: reset the high-pass filter
  accWrite(0x30, 0x2A);                     // INT1_CFG: X or Y or Z above threshold
  return true;
}

// ---- sensing ----------------------------------------------------------------------------------
static void startZero() {
  zeroLeft = ZERO_SAMPLES;
  for (uint8_t i = 0; i < 3; i++) zeroSumA[i] = zeroSumB[i] = 0;
}

static bool sampleBoth() {
  if (!magA.startXYZ() || !magB.startXYZ()) return false;
  uint32_t t0 = micros();
  while (digitalRead(PIN_MAG1_INT) == LOW || digitalRead(PIN_MAG2_INT) == LOW) {
    if (micros() - t0 > 20000UL) return false;
  }
  return magA.readXYZ(rawA) && magB.readXYZ(rawB);
}

static void setTriggered(bool on) {
  triggered = on;
  digitalWrite(PIN_TRIG_OUT, on ? HIGH : LOW);  // output first: everything below is slower
  led(PIN_LED_R, on);
  led(PIN_LED_B, on);
  irBursts(on ? 1 : 2);
  lastActivity = millis();
}

static void processSample() {
  if (zeroLeft) {
    for (uint8_t i = 0; i < 3; i++) { zeroSumA[i] += rawA[i]; zeroSumB[i] += rawB[i]; }
    if (--zeroLeft == 0) {
      for (uint8_t i = 0; i < 3; i++) {
        baseA[i] = (zeroSumA[i] << BASELINE_SHIFT) / ZERO_SAMPLES;
        baseB[i] = (zeroSumB[i] << BASELINE_SHIFT) / ZERO_SAMPLES;
      }
      overtravel = false;
      if (triggered) setTriggered(false);
    }
    return;
  }
  int32_t dA[3], dB[3];
  uint64_t sum = 0;
  for (uint8_t i = 0; i < 3; i++) {
    dA[i] = rawA[i] - (baseA[i] >> BASELINE_SHIFT);
    dB[i] = rawB[i] - (baseB[i] >> BASELINE_SHIFT);
    int64_t d = (int64_t)dA[i] - dB[i];           // a field common to both sensors cancels here
    sum += (uint64_t)(d * d);
  }
  metric = isqrt64(sum);

  if (!triggered) {
    onCount = (metric > cfg.threshold) ? onCount + 1 : 0;
    if (onCount >= cfg.onSamples) { onCount = 0; offCount = 0; setTriggered(true); }
    else if (metric < cfg.threshold / 4U) {
      // at rest: follow slow drift (temperature, creep) so the zero stays put
      for (uint8_t i = 0; i < 3; i++) { baseA[i] += dA[i]; baseB[i] += dB[i]; }
    }
  } else {
    offCount = (metric < cfg.threshold / 2U) ? offCount + 1 : 0;
    if (offCount >= cfg.offSamples) { offCount = 0; overtravel = false; setTriggered(false); }
  }
  if (triggered && !overtravel && metric > cfg.overtravel) {
    overtravel = true;
    irBursts(4);
  }
}

static bool sensorsBegin() {
  bool a = magA.begin(MLX_GAIN_SEL, MLX_RES, MLX_DIG_FILT, MLX_OSR);
  bool b = magB.begin(MLX_GAIN_SEL, MLX_RES, MLX_DIG_FILT, MLX_OSR);
  return a && b;
}

// ---- sleep ------------------------------------------------------------------------------------
static void wakeIsr() {}

static void goToSleep() {
  if (triggered) setTriggered(false);
  magA.idle();
  magB.idle();
  led(PIN_LED_R, false);
  led(PIN_LED_G, false);
  led(PIN_LED_B, false);
  digitalWrite(PIN_IR_TX, LOW);
  (void)accRead(0x26);
  LowPower.attachInterruptWakeup(PIN_ACC_INT1, wakeIsr, RISING, DEEP_SLEEP_MODE);
  LowPower.attachInterruptWakeup(PIN_BTN_ZERO, wakeIsr, FALLING, DEEP_SLEEP_MODE);
  LowPower.deepSleep();
  // ---- awake again: clocks are restored by the library ----
  detachInterrupt(digitalPinToInterrupt(PIN_ACC_INT1));
  detachInterrupt(digitalPinToInterrupt(PIN_BTN_ZERO));
  sensorsOk = sensorsBegin();
  delay(20);
  startZero();   // the probe has just been picked up; settle and re-zero
  lastActivity = millis();
}

// ---- USB serial commands ----------------------------------------------------------------------
static void printStatus() {
  SerialUSB.print("LemonZest probe fw " FW_VERSION "  sensors=");
  SerialUSB.print(sensorsOk ? "ok" : "FAIL");
  SerialUSB.print(" accel=");
  SerialUSB.print(accOk ? "ok" : "FAIL");
  SerialUSB.print(" state=");
  SerialUSB.println(overtravel ? "OVERTRAVEL" : triggered ? "TRIGGERED" : zeroLeft ? "zeroing" : "armed");
  SerialUSB.print("threshold="); SerialUSB.print(cfg.threshold);
  SerialUSB.print(" overtravel="); SerialUSB.print(cfg.overtravel);
  SerialUSB.print(" on="); SerialUSB.print(cfg.onSamples);
  SerialUSB.print(" off="); SerialUSB.print(cfg.offSamples);
  SerialUSB.print(" ir="); SerialUSB.println(cfg.irEnabled);
  SerialUSB.print("metric="); SerialUSB.print(metric);
  SerialUSB.print(" period_us="); SerialUSB.print(periodUs);
  SerialUSB.print(" samples="); SerialUSB.print(sampleCount);
  SerialUSB.print(" errors="); SerialUSB.println(sampleErrors);
  SerialUSB.print("battery_V="); SerialUSB.print(readBattery(), 2);
  SerialUSB.print(" vdd_V="); SerialUSB.print(readVdd(), 2);
  SerialUSB.print(" usb="); SerialUSB.print(usbPowered());
  SerialUSB.print(" charging="); SerialUSB.println(usbPowered() && digitalRead(PIN_CHG_STAT) == LOW);
}

static void printHelp() {
  SerialUSB.println(F("commands:"));
  SerialUSB.println(F("  status            show state, settings, battery"));
  SerialUSB.println(F("  zero              re-zero now (stylus must be free)"));
  SerialUSB.println(F("  thr <counts>      trigger threshold"));
  SerialUSB.println(F("  ot <counts>       over-travel alarm level"));
  SerialUSB.println(F("  on <n> / off <n>  samples needed to trigger / release"));
  SerialUSB.println(F("  ir <0|1>          IR transmit off / on"));
  SerialUSB.println(F("  stream <0|1>      print t_us,ax,ay,az,bx,by,bz,metric,trig every sample"));
  SerialUSB.println(F("  save              store settings in flash"));
  SerialUSB.println(F("  defaults          restore default settings (not saved until 'save')"));
  SerialUSB.println(F("  sleep             sleep now (wakes on motion or button)"));
  SerialUSB.println(F("  dfu               reboot into the USB bootloader for a firmware update"));
}

static void handleLine(char *line) {
  char *arg = strchr(line, ' ');
  long val = 0;
  if (arg) { *arg++ = 0; val = atol(arg); }
  if (!strcmp(line, "status")) printStatus();
  else if (!strcmp(line, "help") || !strcmp(line, "?")) printHelp();
  else if (!strcmp(line, "zero")) { startZero(); SerialUSB.println("zeroing"); }
  else if (!strcmp(line, "thr") && arg && val > 0 && val < 30000) cfg.threshold = (uint16_t)val;
  else if (!strcmp(line, "ot") && arg && val > 0 && val < 60000) cfg.overtravel = (uint16_t)val;
  else if (!strcmp(line, "on") && arg && val > 0 && val < 50) cfg.onSamples = (uint8_t)val;
  else if (!strcmp(line, "off") && arg && val > 0 && val < 50) cfg.offSamples = (uint8_t)val;
  else if (!strcmp(line, "ir") && arg) cfg.irEnabled = val ? 1 : 0;
  else if (!strcmp(line, "stream") && arg) streaming = val != 0;
  else if (!strcmp(line, "save")) { EEPROM.put(0, cfg); SerialUSB.println("saved"); }
  else if (!strcmp(line, "defaults")) { defaults(); SerialUSB.println("defaults loaded"); }
  else if (!strcmp(line, "sleep")) goToSleep();
  else if (!strcmp(line, "dfu")) enterBootloader();
  else { SerialUSB.println("? (type help)"); return; }
  lastActivity = millis();
}

static void pollSerial() {
  static char buf[32];
  static uint8_t len = 0;
  while (SerialUSB.available()) {
    char c = (char)SerialUSB.read();
    if (c == '\r' || c == '\n') {
      if (len) { buf[len] = 0; handleLine(buf); len = 0; }
    } else if (len < sizeof(buf) - 1) {
      buf[len++] = c;
    }
  }
}

// ---- Arduino entry points ---------------------------------------------------------------------
void setup() {
  pinMode(PIN_TRIG_OUT, OUTPUT); digitalWrite(PIN_TRIG_OUT, LOW);
  pinMode(PIN_IR_TX, OUTPUT);    digitalWrite(PIN_IR_TX, LOW);
  pinMode(PIN_MAG_TRIG, OUTPUT); digitalWrite(PIN_MAG_TRIG, LOW);
  pinMode(PIN_LED_R, OUTPUT); pinMode(PIN_LED_G, OUTPUT); pinMode(PIN_LED_B, OUTPUT);
  led(PIN_LED_R, true); led(PIN_LED_G, true); led(PIN_LED_B, true);   // lamp test
  pinMode(PIN_BTN_ZERO, INPUT_PULLUP);
  pinMode(PIN_MAG1_INT, INPUT); pinMode(PIN_MAG2_INT, INPUT); pinMode(PIN_ACC_INT1, INPUT);
  pinMode(PIN_VBUS_DET, INPUT); pinMode(PIN_CHG_STAT, INPUT_PULLUP);
  pinMode(PIN_MAG1_CS, OUTPUT); digitalWrite(PIN_MAG1_CS, HIGH);
  pinMode(PIN_MAG2_CS, OUTPUT); digitalWrite(PIN_MAG2_CS, HIGH);
  pinMode(PIN_ACC_CS, OUTPUT);  digitalWrite(PIN_ACC_CS, HIGH);
  analogReadResolution(12);

  SerialUSB.begin(115200);
  EEPROM.get(0, cfg);
  if (cfg.magic != SETTINGS_MAGIC) defaults();

  SPI.setMOSI(PIN_MOSI); SPI.setMISO(PIN_MISO); SPI.setSCLK(PIN_SCK);
  SPI.begin();
  delay(10);
  sensorsOk = sensorsBegin();
  accOk = accBegin();
  LowPower.begin();

  delay(300);
  led(PIN_LED_R, false); led(PIN_LED_G, false); led(PIN_LED_B, false);
  startZero();
  lastActivity = millis();
}

void loop() {
  uint32_t nowMs = millis();
  pollSerial();

  if (!sensorsOk) {                       // fault: both LEDs blink together, keep retrying
    bool on = (nowMs / 150) & 1;
    led(PIN_LED_R, on); led(PIN_LED_G, on);
    static uint32_t lastTry = 0;
    if (nowMs - lastTry > 1000) { lastTry = nowMs; sensorsOk = sensorsBegin(); if (sensorsOk) startZero(); }
    return;
  }

  if (sampleBoth()) {
    uint32_t t = micros();
    periodUs = t - lastSampleUs;
    lastSampleUs = t;
    sampleCount++;
    processSample();
    if (streaming) {
      SerialUSB.print(t);
      for (uint8_t i = 0; i < 3; i++) { SerialUSB.print(','); SerialUSB.print(rawA[i]); }
      for (uint8_t i = 0; i < 3; i++) { SerialUSB.print(','); SerialUSB.print(rawB[i]); }
      SerialUSB.print(','); SerialUSB.print(metric);
      SerialUSB.print(','); SerialUSB.println(triggered);
    }
  } else {
    sampleErrors++;
  }

  // zero button: press and release with the stylus free
  static bool btnWas = false;
  bool btn = digitalRead(PIN_BTN_ZERO) == LOW;
  if (btn && !btnWas) { startZero(); lastActivity = nowMs; }
  btnWas = btn;

  if (digitalRead(PIN_ACC_INT1) == HIGH) lastActivity = nowMs;   // being handled or the machine is moving it

  // green: steady while zeroing, short blink every 2 s when armed, fast blink on over-travel (with red)
  if (overtravel) { bool on = (nowMs / 100) & 1; led(PIN_LED_G, on); led(PIN_LED_R, on); }
  else if (zeroLeft) led(PIN_LED_G, true);
  else led(PIN_LED_G, (nowMs % 2000) < 30);

  if (!usbPowered() && !triggered && nowMs - lastActivity > SLEEP_AFTER_MS) goToSleep();
}
