# Design notes

Two boards that drop onto the standoffs of `probe v218`. Board B is 0.6 mm, 2-layer. Board A is **0.8 mm, 4-layer**
(signals / GND plane / 3V3 plane / signals): it would not route on two layers, and JLCPCB's thinnest 4-layer is 0.8 mm.
The inner face still sits on the standoffs, so the sensor-to-magnet gap is unchanged; the outer face is 0.2 mm further out
(the three front screw heads in the model now sink 0.2 mm into the board - seat them 0.2 mm higher or order 0.6 mm 4-layer elsewhere).

Status: both boards fully routed (0 unconnected), DRC clean apart from mounting-hole/test-pad courtyard overlaps.
Both are placed in the Fusion document as `probe_sensor_A` and `probe_power_B`; the placeholder bodies Body201, Body209, Body84, Body127 are hidden.

| Board | Fusion position | Size | Carries |
|---|---|---|---|
| **A - sensor** (`probe_sensor_A`) | front, -Y side (replaces Body201) | 23.5 x 21.0 mm with the lower tab | 2x MLX90393, STM32L412, LIS2DH12 wake accelerometer, USB-C, status + IR LEDs, zero button |
| **B - power** (`probe_power_B`) | back, +Y side (replaces Body209, battery-clip side) | 23.5 x 17.8 mm | LiPo charger, cell protection, 3.3 V LDO, IR LEDs, NPN wired-test output, battery pads |

"Outer face" = KiCad F.Cu (faces away from the probe). "Inner face" = B.Cu (faces the mechanism).
Board coordinates: KiCad (100 + u, 137 - v) mm, where u/v are the Fusion X/Z of the probe (board B uses u = -X).

## What came from the Discord thread

| Said in the channel | What the boards do |
|---|---|
| 2x MLX90393, ~6 mm apart, differential in X, Z for the 2 mm over-travel alarm, temp comp on both chips | U1/U2 sit on the inner face at exactly the two placeholder positions in v218 (5.6 mm apart, straddling the 3 x 1.5 mm magnet). Both share SPI and one TRIG line so the two conversions start at the same instant. |
| "dont put anything on the backside directly behind the 2 mag chips, might need mumetal patch" | Outer face is component-free for |u| < 2.5 mm from the tab up to v = 36.6 mm. |
| 0.6 mm thick PCB | Board B is 0.6 mm. Board A is 0.8 mm 4-layer (see top). |
| Test version: "2 mags, an mcu and usb out, and a few colour leds"; "for now, just do npn output" | STM32L412 with native USB (USB-C on board A), red/green LEDs, and an MMBT3904 open-collector output on board B (J3: OC / GND / 5 V in). |
| Side A = sensors + MCU + wake accel, side B = power + IR TX, LEDs both sides | Same split. Each board has two 940 nm IR LEDs and a visible status LED on its outer face. |
| LIR1040 35 mAh, round pack with soldered leads; "MUST include a suitable charge controller and protection" (Dan Mills) | MCP73831 (the SOT-23-5 part Dan linked) set to 21 mA (0.6C, "lower than 1C for better life"), DW01A + two NFETs for over-charge / over-discharge / short protection, battery leads solder to J2. |
| STM accelerometer to wake, sleep for weeks | LIS2DH12 INT1 goes to PA2 (a wake-up pin). XC6206 LDO draws about 1 uA. |
| USB-C port for charging and tweaking code | USB-C on board A edge; the STM32L412 has a ROM USB DFU bootloader (BOOT0 test pad), no programmer needed. |
| "rest zero" button | SW1 on board A outer face. |
| Dan Mills: analog Hall + comparator would be faster than the MLX90393 SPI path | Not done on this board (shopkeeper: "save that for later"). The shared TRIG line and both INT/DRDY lines are wired so firmware can run the MLX parts in their fastest single-axis mode; a comparator front end is the next revision if latency is the limit. |

## Link between the boards (J2 on A, J1 on B)

1x8 holes on 1.27 mm pitch, same X/Z on both boards (X = -6.6 mm, Z = 45.5 down to 36.6 mm), so eight straight
wires cross outside the spring: 1 VBUS, 2 GND, 3 VBAT, 4 +3V3, 5 IR_TX, 6 TRIG_OUT, 7 LED_B, 8 CHG_STAT.

## MCU pin map (STM32L412KBU6, UFQFPN-32)

| Pin | Net | Pin | Net |
|---|---|---|---|
| PA0 | MAG1_INT (DRDY) | PA10 | CHG_STAT (via 100k) |
| PA1 | VBAT_SENSE (1M/1M divider) | PA11 / PA12 | USB D- / D+ |
| PA2 | ACC_INT1 (wake) | PA13 / PA14 | SWDIO / SWCLK (test pads) |
| PA3 | MAG_TRIG (both sensors) | PA15 | LED_B (status LED on board B) |
| PA4 | MAG1_CS | PB3 | MAG2_INT (DRDY) |
| PA5 / PA6 / PA7 | SCK / MISO / MOSI | | |
| PB0 | MAG2_CS | PB6 | IR_TX |
| PB1 | ACC_CS | PB7 | TRIG_OUT (NPN output) |
| PA8 | BTN_ZERO | PH3 | BOOT0 (10k pull-down, test pad) |
| PC14 / PC15 | LED_R / LED_G (sink, 3 mA max pins; 1k series) | PB4 / PB5 | spare |
| PA9 | VBUS_DET (100k/100k) | NRST | test pad + 100n |
