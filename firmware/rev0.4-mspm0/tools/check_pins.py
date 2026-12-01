"""Compare the firmware pin map (src/board.h) with the board netlist (hardware/tools/gen_sch.py).
Fails if a net is on a different MCU pin in the two files, or if a signal net of the MCU is missing from the firmware.
usage: python tools/check_pins.py"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
# VQFN-32 package pin -> port A bit (MSPM0G3507 / G3519 RHB datasheet pin table, as used in docs/design-notes.md)
PORT = {1: 0, 2: 1, 8: 4, 9: 5, 10: 6, 11: 7, 12: 8, 13: 9, 14: 10, 15: 11, 16: 12, 17: 13, 18: 14, 19: 15, 20: 16,
        21: 17, 22: 18, 23: 19, 24: 20, 25: 21, 26: 22}
NOT_FIRMWARE = {"NRST", "VDD", "GND", "VCORE", "SWDIO", "SWCLK"}

gen = open(os.path.join(REPO, "hardware", "tools", "gen_sch.py"), encoding="utf-8").read()
body = gen[gen.index("MCU = {"):]
body = body[:body.index("}")]
board = {net: PORT[int(pin)] for pin, net in re.findall(r'"(\d+)": "(\w+)"', body) if net not in NOT_FIRMWARE}
hdr = open(os.path.join(HERE, "..", "src", "board.h"), encoding="utf-8").read()
fw = {net: int(bit) for net, bit in re.findall(r"PIN\((\w+), (\d+), IOMUX_PINCM\d+\)", hdr)}

bad = ["%s: board PA%d, firmware PA%d" % (n, board[n], fw[n]) for n in board if n in fw and board[n] != fw[n]]
bad += ["%s (PA%d) is on the board but not in board.h" % (n, board[n]) for n in board if n not in fw]
bad += ["%s is in board.h but not on the MCU in the netlist" % n for n in fw if n not in board]
print("%d nets compared" % len(board))
for b in bad:
    print("FAIL", b)
print("pin map matches the netlist" if not bad else "%d mismatches" % len(bad))
sys.exit(1 if bad else 0)
