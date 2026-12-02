"""Run the compiled firmware on an emulated Cortex-M0+ with simulated chips on the pins, and check what it does.

The CPU is Unicorn; the board is modelled here: a BQ25155, two MLX90394 and a LIS2DW12 as far as the firmware
uses them, wired to the port A pins named in src/board.h. The models are written from the same register maps
the firmware uses, so this checks the firmware's logic and bus code, NOT whether the real chips behave this way.
Interrupts are not emulated: the millisecond counter is written into RAM from the cycle count.

usage: python tools/sim.py   (after build.sh; needs `pip install unicorn`, and GCC=<prefix> if not on PATH)
"""
import os, re, subprocess, sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_BLOCK, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_R0

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GCC = os.environ.get("GCC", "arm-none-eabi-")
CPU_HZ = 32_000_000

# Addresses from TI's mspm0g351x.h (offsets taken with offsetof() through the compiler).
GPIOA, IOMUX, SYSCTL = 0x400A0000, 0x40428000, 0x400AF000
DOUT, DOUTSET, DOUTCLR, DOUTTGL, DOE, DOESET, DOECLR, DIN = 0x1280, 0x1290, 0x12A0, 0x12B0, 0x12C0, 0x12D0, 0x12E0, 0x1380
RSTCAUSE, PMODECFG, SHDNIOREL = 0x1220, 0x1140, 0x131C
WAKE_FROM_SHUTDOWN, SHUTDOWN = 5, 2


def pins_from_header():
    """{net: (bit, pincm number)} from the PIN() lines of board.h."""
    src = open(os.path.join(ROOT, "src", "board.h"), encoding="utf-8").read()
    return {m[0]: (int(m[1]), int(m[2])) for m in re.findall(r"PIN\((\w+), (\d+), IOMUX_PINCM(\d+)\)", src)}


PIN = pins_from_header()
BIT = {n: 1 << b for n, (b, _) in PIN.items()}


class I2CSlave:
    """Bit-level I2C slave with an 8-bit register pointer that auto-increments."""

    def __init__(self, addr):
        self.addr, self.sda_out, self.active, self.present = addr, 1, False, True
        self.scl, self.sda, self.nacks = 1, 1, 0

    def reset_bus(self):
        self.sda_out, self.active, self.scl, self.sda = 1, False, 1, 1

    def step(self, scl, sda):
        if self.scl and scl:
            if self.sda and not sda:      # START
                self.active, self.phase, self.bits, self.shift, self.acking, self.first = True, "addr", 0, 0, False, True
                self.sda_out = 1
            elif not self.sda and sda:    # STOP
                self.active, self.sda_out = False, 1
        elif not self.scl and scl and self.active:
            self.rise(sda)
        elif self.scl and not scl and self.active:
            self.fall()
        self.scl, self.sda = scl, sda

    def rise(self, sda):
        if self.phase in ("addr", "wr"):
            if self.bits < 8:
                self.shift, self.bits = (self.shift << 1) | sda, self.bits + 1
        elif self.rbit == 9:
            self.master_ack = sda == 0

    def fall(self):
        if self.phase in ("addr", "wr"):
            if self.acking:
                self.acking, self.sda_out, self.bits, self.shift = False, 1, 0, 0
                if self.phase == "addr" and self.read:
                    self.phase, self.rbit = "rd", 0
                    self.load()
                elif self.phase == "addr":
                    self.phase = "wr"
            elif self.bits == 8:
                ack = self.byte(self.shift)
                if ack:
                    self.acking, self.sda_out = True, 0
                else:
                    self.active, self.nacks = False, self.nacks + 1
        elif self.rbit < 8:
            self.sda_out = (self.out >> (7 - self.rbit)) & 1
            self.rbit += 1
        elif self.rbit == 8:
            self.sda_out, self.rbit = 1, 9
        elif self.master_ack:
            self.rbit = 0
            self.load()
        else:
            self.active = False

    def load(self):
        self.out = self.read_reg(self.ptr) & 0xFF
        self.ptr = (self.ptr + 1) & 0xFF
        self.sda_out, self.rbit = (self.out >> 7) & 1, 1

    def byte(self, v):
        if self.phase == "addr":
            self.read = v & 1
            return self.present and (v >> 1) == self.addr
        if self.first:
            self.ptr, self.first = v, False
        else:
            self.write_reg(self.ptr, v)
            self.ptr = (self.ptr + 1) & 0xFF
        return True


class Charger(I2CSlave):
    def __init__(self, board, vbat):
        super().__init__(0x6B)
        self.b, self.reg = board, {0x00: 0, 0x17: 0x00, 0x1D: 0xB0, 0x40: 0x02, 0x58: 0, 0x6F: 0x35}
        raw = int(vbat / 6.0 * 65536)
        self.vbat = (raw >> 8, raw & 0xFF)
        self.unknown = []

    def read_reg(self, r):
        if r in (0x42, 0x43):   # battery ADC: valid only after a conversion was enabled and started
            ok = self.reg[0x58] & 0x08 and self.reg[0x40] & 0x20
            return self.vbat[r - 0x42] if ok else 0
        if r not in self.reg:
            self.unknown.append(("read", r))
        return self.reg.get(r, 0)

    def write_reg(self, r, v):
        if r not in self.reg:
            self.unknown.append(("write", r, v))
        was = self.reg.get(0x1D, 0) & 0x80
        self.reg[r] = v
        if r == 0x1D and (v & 0x80) != was:
            self.b.log("sensor rail %s" % ("on" if v & 0x80 else "off"))
            for m in self.b.mags:
                m.power_cycle()


class Mag(I2CSlave):
    def __init__(self, board, base, name):
        super().__init__(0x10)
        self.b, self.base, self.name = board, base, name
        self.power_cycle()

    def power_cycle(self):
        self.reg, self.ready_at, self.drdy, self.data, self.unknown = {0x0A: 0x94, 0x0B: 0xAA, 0x0E: 0x70, 0x0F: 0x08, 0x14: 0xE1, 0x15: 0x95}, None, 0, [0] * 6, []
        self.reset_bus()

    def read_reg(self, r):
        if self.ready_at is not None and self.b.cycles >= self.ready_at:
            self.ready_at, self.drdy = None, 1
        if r == 0x00:
            return self.drdy
        if 1 <= r <= 6:
            return self.data[r - 1]
        if r == 0x07:
            self.drdy = 0
            return getattr(self, 'ovf', 0)
        if r not in self.reg:
            self.unknown.append(("read", r))
        return self.reg.get(r, 0)

    def write_reg(self, r, v):
        if r == 0x11 and v == 0x06:
            self.reg.update({0x0E: 0x70, 0x0F: 0x08, 0x14: 0xE1, 0x15: 0x95})
        elif r == 0x0E:
            self.reg[r] = v
            if v & 0x0F == 1:   # single measurement: sample the field now; ready after the datasheet conversion time
                f = self.b.field(self.name)
                self.data = [x for c in f for x in (c & 0xFF, (c >> 8) & 0xFF)]
                self.ovf = sum(1 << i for i, c in enumerate(f) if abs(c - 65536 if c > 32767 else c) > 32752)
                fxy, fz = (self.reg[0x14] >> 3) & 7, self.reg[0x15] & 7
                us = 2 * (113 + 107 * 2 ** fxy) + (113 + 107 * 2 ** fz) + 73
                self.ready_at = self.b.cycles + int(us * 1e-6 * CPU_HZ)
        elif r in (0x0F, 0x14, 0x15):
            self.reg[r] = v
        else:
            self.unknown.append(("write", r, v))


class Accel:
    """LIS2DW12 on SPI mode 3. INT1 goes high on 'motion' once the firmware has enabled the wake-up interrupt."""

    def __init__(self, present=True):
        self.reg, self.cs, self.sck, self.miso, self.int1, self.present = {0x0F: 0x44 if present else 0x00}, 1, 1, 0, 0, present
        self.n = 0

    def step(self, cs, sck, mosi):
        if self.cs and not cs:
            self.n, self.cmd, self.inb, self.out = 0, 0, 0, 0
        if not cs and not self.sck and sck:       # rising edge: sample MOSI
            self.inb = ((self.inb << 1) | mosi) & 0xFF
            self.n += 1
            if self.n == 8:
                self.cmd = self.inb
                if self.cmd & 0x80:
                    r = self.cmd & 0x7F
                    self.out = self.reg.get(r, 0)
                    if r == 0x3B:
                        self.int1 = 0
            elif self.n == 16 and not self.cmd & 0x80:
                self.reg[self.cmd & 0x7F] = self.inb
        if not cs and self.sck and not sck and self.n >= 8:   # falling edge: next output bit
            self.miso = (self.out >> 7) & 1
            self.out = (self.out << 1) & 0xFF
        self.cs, self.sck = cs, sck

    def motion(self):
        if self.present and self.reg.get(0x23, 0) & 0x20 and self.reg.get(0x3F, 0) & 0x20:
            self.int1 = 1


class Board:
    def __init__(self, image, syms, vbat=3.9, accel=True, reset_cause=0, scenario=None):
        self.syms, self.scenario = syms, scenario or {}
        self.cycles, self.ms, self.dout, self.doe = 0, 0, 0, 0
        self.pincm, self.sys, self.events, self.shutdown, self.problems = {}, {RSTCAUSE: reset_cause}, [], None, []
        self.charger = Charger(self, vbat)
        self.mags = [Mag(self, (120, -340, 2600), "a"), Mag(self, (-80, 210, -2450), "b")]
        self.acc = Accel(accel)
        self.ir_on_at, self.ir_pulses, self.ir_max_on, self.ir_total_on, self.trig = None, [], 0, 0, 0
        self.noise = 12345
        uc = self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        uc.mem_map(0x00000000, 0x80000)
        uc.mem_map(0x20200000, 0x10000)
        uc.mem_map(0xE0000000, 0x100000)
        uc.mmio_map(0x40000000, 0x1000000, self.mmio_read, None, self.mmio_write, None)
        uc.mem_write(0, image)
        uc.reg_write(UC_ARM_REG_SP, int.from_bytes(image[0:4], "little"))
        self.entry = int.from_bytes(image[4:8], "little")
        uc.hook_add(UC_HOOK_BLOCK, self.on_block)
        d = syms["DL_Common_delayCycles"] & ~1
        uc.hook_add(UC_HOOK_CODE, self.on_delay, begin=d, end=d)

    # ---- time ----
    def log(self, what):
        self.events.append((self.cycles / CPU_HZ * 1000.0, what))

    def tick(self, n):
        self.cycles += n
        ms = self.cycles * 1000 // CPU_HZ
        if ms != self.ms:
            self.ms = ms
            self.uc.mem_write(self.syms["ms_ticks"], (ms & 0xFFFFFFFF).to_bytes(4, "little"))
            idle = self.scenario.get("idle")
            if idle and ms >= idle:   # as if the last activity had been 121 s earlier (a real wait is too slow to emulate)
                self.scenario["idle"] = None
                at = self.syms["last_activity"]
                self.seen_activity = int.from_bytes(self.uc.mem_read(at, 4), "little")
                self.uc.mem_write(at, ((self.seen_activity - 121000) & 0xFFFFFFFF).to_bytes(4, "little"))
                self.log("last activity (at %d ms) moved back 121 s" % self.seen_activity)
        if self.cycles >= self.limit or self.shutdown is not None:
            self.uc.emu_stop()

    def on_block(self, uc, addr, size, _):
        self.tick(max(size // 2, 1))

    def on_delay(self, uc, addr, size, _):
        self.tick(uc.reg_read(UC_ARM_REG_R0))
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)

    def between(self, key):
        w = self.scenario.get(key)
        return bool(w) and any(a <= self.ms < b for a, b in w)

    # ---- the outside world ----
    def field(self, name):
        m = self.mags[0] if name == "a" else self.mags[1]
        v = list(m.base)
        s = 1 if name == "a" else -1
        if self.between("touch"):
            v[2] += 300 if name == "a" else -250
        if self.between("common"):
            v = [x + 800 for x in v]
        if self.between("overtravel"):
            v[2] += s * 4500
        for i in range(3):
            self.noise = (self.noise * 1103515245 + 12345) & 0x7FFFFFFF
            v[i] += (self.noise >> 16) % 7 - 3
        return [x & 0xFFFF for x in v]

    def rail(self):
        return bool(self.charger.reg[0x1D] & 0x80)

    def mcu(self, net):
        """Level the MCU drives on a pin, or None if the pin is not driven."""
        return (1 if self.dout & BIT[net] else 0) if self.doe & BIT[net] else None

    def level(self, net):
        d = self.mcu(net)
        if d is not None:
            return d
        if net in ("SDA1", "SCL1", "SDA2", "SCL2"):
            m = self.mags[0] if net.endswith("1") else self.mags[1]
            return (m.sda_out if net.startswith("SDA") else 1) if self.rail() else 0
        if net == "BQ_SDA":
            return self.charger.sda_out
        if net == "BQ_SCL":
            return 1
        if net == "MISO":
            return self.acc.miso
        if net == "ACC_INT1":
            return self.acc.int1
        if net == "BTN_ZERO":
            return 1 if self.between("button") else 0
        if net in ("MAG1_INT", "MAG2_INT"):
            return 1 if self.rail() else 0
        return 0

    def update(self):
        for led in ("LED_1", "LED_2"):
            if self.mcu(led) == 1:
                self.problems.append("%s driven high at %.1f ms" % (led, self.ms))
        for net in ("SDA1", "SCL1", "SDA2", "SCL2", "BQ_SDA", "BQ_SCL"):
            if self.mcu(net) == 1:
                self.problems.append("%s driven high at %.1f ms" % (net, self.ms))
        self.charger.present = self.level("BQ_LP") == 1
        self.charger.reg[0x00] = 1 if self.between("usb") else 0
        self.mags[1].present = not self.between("fault")
        if self.between("motion"):
            self.acc.motion()
        for dev, sda, scl, live in ((self.charger, "BQ_SDA", "BQ_SCL", True), (self.mags[0], "SDA1", "SCL1", self.rail()),
                                    (self.mags[1], "SDA2", "SCL2", self.rail())):
            if live:
                a = self.mcu(sda)
                dev.step(self.level(scl), (1 if a is None else a) & dev.sda_out)
        self.acc.step(self.level("ACC_CS"), self.level("SCK"), self.level("MOSI"))
        ir, trig = self.mcu("IR_TX") == 1, self.mcu("TRIG_OUT") == 1
        if ir and self.ir_on_at is None:
            self.ir_on_at = self.cycles
        elif not ir and self.ir_on_at is not None:
            on = self.cycles - self.ir_on_at
            self.ir_pulses.append((self.ir_on_at, on))
            self.ir_max_on, self.ir_total_on, self.ir_on_at = max(self.ir_max_on, on), self.ir_total_on + on, None
        if trig != self.trig:
            self.trig = trig
            self.log("TRIG_OUT %s" % ("HIGH" if trig else "low"))

    def mmio_read(self, uc, off, size, _):
        a = 0x40000000 + off
        if a == GPIOA + DIN:
            return sum(BIT[n] for n in PIN if self.level(n))
        if a == GPIOA + DOUT:
            return self.dout
        if a == GPIOA + DOE:
            return self.doe
        if IOMUX + 4 <= a < IOMUX + 4 + 4 * 256:
            return self.pincm.get((a - IOMUX - 4) // 4 + 1, 0)
        if SYSCTL <= a < SYSCTL + 0x2000:
            return self.sys.get(a - SYSCTL, 0)
        return 0

    def mmio_write(self, uc, off, size, val, _):
        a = 0x40000000 + off
        if a == GPIOA + DOUT: self.dout = val
        elif a == GPIOA + DOUTSET: self.dout |= val
        elif a == GPIOA + DOUTCLR: self.dout &= ~val
        elif a == GPIOA + DOUTTGL: self.dout ^= val
        elif a == GPIOA + DOE: self.doe = val
        elif a == GPIOA + DOESET: self.doe |= val
        elif a == GPIOA + DOECLR: self.doe &= ~val
        elif IOMUX + 4 <= a < IOMUX + 4 + 4 * 256:
            self.pincm[(a - IOMUX - 4) // 4 + 1] = val
            return
        elif SYSCTL <= a < SYSCTL + 0x2000:
            self.sys[a - SYSCTL] = val
            if a - SYSCTL == PMODECFG and val == SHUTDOWN:
                self.shutdown = self.ms
                self.log("SHUTDOWN requested")
            return
        else:
            return
        self.update()

    def run(self, ms):
        self.limit = self.cycles + ms * (CPU_HZ // 1000)
        pc = self.entry if self.cycles == 0 else self.uc.reg_read(UC_ARM_REG_PC)
        self.uc.emu_start(pc | 1, 0xFFFFFFF0)
        return self

    def ir_codes(self):
        """[(ms, bursts)]: pulses closer than 0.3 ms form a burst, bursts closer than 3 ms form a code."""
        codes, last = [], None
        for at, on in self.ir_pulses:
            if last is None or at - last > 0.003 * CPU_HZ:
                codes.append([at / CPU_HZ * 1000.0, 1])
            elif at - last > 0.0003 * CPU_HZ:
                codes[-1][1] += 1
            last = at + on
        return [(t, n) for t, n in codes]


def load():
    elf = os.path.join(ROOT, "build", "probe.elf")
    binf = os.path.join(ROOT, "build", "probe.bin")
    subprocess.run([GCC + "objcopy", "-O", "binary", elf, binf], check=True)
    out = subprocess.run([GCC + "nm", elf], check=True, capture_output=True, text=True).stdout
    syms = {l.split()[2]: int(l.split()[0], 16) for l in out.splitlines() if len(l.split()) == 3}
    return open(binf, "rb").read(), syms


RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    print("  %-4s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""))


def show(b):
    names = {1: "HIT", 2: "READY", 3: "BATTERY LOW", 4: "ALARM"}
    rows = [(t, e) for t, e in b.events] + [(t, "IR code %d (%s)" % (n, names.get(n, "?"))) for t, n in b.ir_codes()]
    for t, e in sorted(rows):
        print("    %9.1f ms  %s" % (t, e))


def sleep_state_ok(b):
    low = all(b.mcu(n) == 0 for n in ("IR_TX", "TRIG_OUT", "SDA1", "SCL1", "SDA2", "SCL2", "BQ_LP"))
    leds = b.mcu("LED_1") is None and b.mcu("LED_2") is None
    wake = bool(b.pincm.get(PIN["ACC_INT1"][1], 0) & (1 << 27))      # IOMUX WUEN
    btn = not b.pincm.get(PIN["BTN_ZERO"][1], 0) & (1 << 27)
    return low and leds and wake and btn and not b.rail(), "pins low=%s leds off=%s motion wake=%s button not a wake=%s rail off=%s" % (
        low, leds, wake, btn, not b.rail())


def main():
    image, syms = load()

    print("Run 1: normal session")
    sc = {"touch": [(1500, 1800)], "common": [(2200, 2400)], "overtravel": [(2800, 3000)], "button": [(3300, 3400), (5200, 7400)],
          "fault": [(4000, 4100)]}
    b = Board(image, syms, scenario=sc).run(8000)
    show(b)
    codes = [n for _, n in b.ir_codes()]
    check("IR code sequence", codes == [2, 1, 2, 1, 4, 2, 2, 4, 2], str(codes))
    trig = [(t, e) for t, e in b.events if e.startswith("TRIG_OUT")]
    check("wired output: two touches, nothing from the common-mode field", [e for _, e in trig] == ["TRIG_OUT HIGH", "TRIG_OUT low"] * 2
          and 1500 <= trig[0][0] < 1510 and 2800 <= trig[2][0] < 2810, "rises at %s ms" % [round(t, 1) for t, e in trig if "HIGH" in e])
    check("trigger latency under 5 ms (with a 1.5 ms conversion assumed)", trig[0][0] - 1500 < 5, "%.2f ms" % (trig[0][0] - 1500))
    check("output released within 20 ms of the touch ending", 1800 <= trig[1][0] < 1820, "%.1f ms" % (trig[1][0] - 1800))
    check("IR never on longer than 20 us at a time", b.ir_max_on <= 20 * 32, "%.1f us" % (b.ir_max_on / 32))
    check("IR duty over the run under 1 percent", b.ir_total_on / b.cycles < 0.01, "%.3f %%" % (100.0 * b.ir_total_on / b.cycles))
    check("no pin driven the wrong way", not b.problems, "; ".join(b.problems[:3]))
    check("no register touched outside the models", not b.charger.unknown and not any(m.unknown for m in b.mags),
          str(b.charger.unknown + b.mags[0].unknown + b.mags[1].unknown)[:120])
    check("charger watchdog disabled", bool(b.charger.reg[0x17] & 0x10))
    check("button held 2 s: shutdown", b.shutdown is not None and 7200 <= b.shutdown < 8100, str(b.shutdown))
    ok, d = sleep_state_ok(b)
    check("state at shutdown", ok, d)

    print("Run 2: wake from shutdown, low cell, motion, then idle for 2 minutes")
    b = Board(image, syms, vbat=3.3, reset_cause=WAKE_FROM_SHUTDOWN, scenario={"idle": 1500, "motion": [(1200, 1210)]}).run(3000)
    show(b)
    check("pins released after wake (SHDNIOREL written)", b.sys.get(SHDNIOREL, 0) == 0x91000001, hex(b.sys.get(SHDNIOREL, 0)))
    check("battery-low code sent", 3 in [n for _, n in b.ir_codes()])
    check("motion restarted the idle timer and the interrupt was cleared", b.acc.int1 == 0 and 1200 <= b.seen_activity < 1220, "%d ms" % b.seen_activity)
    check("idle timeout: shutdown", b.shutdown is not None, str(b.shutdown))
    ok, d = sleep_state_ok(b)
    check("state at shutdown", ok, d)

    print("Run 3: accelerometer missing, button held")
    b = Board(image, syms, accel=False, scenario={"button": [(1000, 3300)]}).run(4000)
    show(b)
    check("sleep refused (nothing could wake it)", b.shutdown is None)

    print("Run 4: charger silent")
    b = Board(image, syms, scenario={"touch": [(1200, 1300)]})
    b.charger.addr = 0x00
    b.run(1600)
    show(b)
    check("still triggers with the sensor rail at its default", any(e == "TRIG_OUT HIGH" for _, e in b.events))

    print("%d checks, %d failed" % (len(RESULTS), RESULTS.count(False)))
    sys.exit(1 if False in RESULTS else 0)


if __name__ == "__main__":
    main()
