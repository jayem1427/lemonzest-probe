// Minimal MLX90393 driver, 4-wire SPI (mode 3), single-measurement mode.
// Commands and registers follow the Melexis datasheet rev 012.
#pragma once
#include <Arduino.h>
#include <SPI.h>

class Mlx90393 {
 public:
  explicit Mlx90393(uint32_t cs) : cs_(cs) {}

  // Reset and configure. Returns false if the sensor does not answer or reports an error.
  bool begin(uint8_t gainSel, uint8_t res, uint8_t digFilt, uint8_t osr) {
    pinMode(cs_, OUTPUT);
    digitalWrite(cs_, HIGH);
    command(0x80);            // EX: leave any running mode
    delay(2);
    command(0xF0);            // RT: reset
    delay(3);
    uint16_t r0;
    if (!readReg(0x00, r0)) return false;
    r0 = (r0 & 0xFF8F) | ((uint16_t)(gainSel & 7) << 4);
    if (!writeReg(0x00, r0)) return false;
    uint16_t r1;
    if (!readReg(0x01, r1)) return false;
    r1 = (r1 & 0x1FFF) | 0x4000;   // COMM_MODE = SPI only, TRIG_INT_SEL = 0
    r1 &= ~(1u << 11);             // EXT_TRIG off
    if (!writeReg(0x01, r1)) return false;
    uint16_t r2 = (osr & 3) | ((digFilt & 7) << 2) | ((res & 3) << 5) | ((res & 3) << 7) | ((res & 3) << 9);
    if (!writeReg(0x02, r2)) return false;
    uint16_t check;
    return readReg(0x02, check) && ((check & 0x07FF) == (r2 & 0x07FF));
  }

  // Start one conversion of X, Y and Z. The INT pin goes high when it is ready.
  bool startXYZ() { return (command(0x30 | 0x0E) & 0x10) == 0; }

  // Read the last conversion. v = {x, y, z} in raw counts.
  bool readXYZ(int16_t v[3]) {
    uint8_t b[7];
    select();
    SPI.transfer(0x40 | 0x0E);
    for (uint8_t i = 0; i < 7; i++) b[i] = SPI.transfer(0x00);
    release();
    v[0] = (int16_t)((b[1] << 8) | b[2]);
    v[1] = (int16_t)((b[3] << 8) | b[4]);
    v[2] = (int16_t)((b[5] << 8) | b[6]);
    return (b[0] & 0x10) == 0;
  }

  void idle() { command(0x80); }   // EX: back to idle (a few uA)

  uint8_t command(uint8_t c) {
    select();
    SPI.transfer(c);
    uint8_t status = SPI.transfer(0x00);
    release();
    return status;
  }

  bool readReg(uint8_t addr, uint16_t &value) {
    select();
    SPI.transfer(0x50);
    SPI.transfer(addr << 2);
    uint8_t status = SPI.transfer(0x00);
    uint8_t hi = SPI.transfer(0x00);
    uint8_t lo = SPI.transfer(0x00);
    release();
    value = ((uint16_t)hi << 8) | lo;
    return status != 0xFF && (status & 0x10) == 0;
  }

  bool writeReg(uint8_t addr, uint16_t value) {
    select();
    SPI.transfer(0x60);
    SPI.transfer(value >> 8);
    SPI.transfer(value & 0xFF);
    SPI.transfer(addr << 2);
    uint8_t status = SPI.transfer(0x00);
    release();
    return status != 0xFF && (status & 0x10) == 0;
  }

 private:
  void select() {
    SPI.beginTransaction(SPISettings(2000000, MSBFIRST, SPI_MODE3));
    digitalWrite(cs_, LOW);
  }
  void release() {
    digitalWrite(cs_, HIGH);
    SPI.endTransaction();
  }
  uint32_t cs_;
};
