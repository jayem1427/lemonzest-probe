"""Design-logic checks on the netlist in gen_sch.py: things ERC/DRC cannot see.
usage: checks.py [path/to/gen_sch.py]   -> prints a report, writes docs/logic-checks.md, exit 1 on any FAIL.
Each check states a rule and applies it to every part or net, so a rule cannot be used on one part and ignored on another."""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "gen_sch.py")
ROOT = os.path.abspath(os.path.join(HERE, ".."))
t = open(SRC, encoding="utf-8").read()
ns = {"os": os, "__file__": SRC}
exec(t[t.index("ROOT ="):t.index("BIG =")], ns)
BOARDS = {"A": ns["A"], "B": ns["B"]}
out, fails, warns = [], 0, 0


def say(level, rule, detail):
    global fails, warns
    fails += level == "FAIL"
    warns += level == "WARN"
    out.append((level, rule, detail))


def parts(b):
    return [(sym, fp, ref, val, nets) for grp in BOARDS[b].values() for (sym, fp), ref, val, nets in grp]


def nets(b):
    n = collections.defaultdict(list)
    for sym, fp, ref, val, pn in parts(b):
        for pin, net in pn.items():
            n[net].append((ref, pin))
    return n


NA, NB = nets("A"), nets("B")
LINK = set(ns["LINKNETS"].values())
fitted = lambda val: "DNP" not in val

# 1 --- every net goes somewhere
for b, n in (("A", NA), ("B", NB)):
    other = NB if b == "A" else NA
    for net, pins in n.items():
        refs = {r for r, _ in pins}
        if len(pins) < 2 or (net in LINK and len(refs) == 1 and net not in other):
            say("FAIL", "net has a single pin", "board %s net %s: %s" % (b, net, pins))
    for net in LINK:
        if len({r for r, _ in n.get(net, [])}) < 2:
            say("FAIL", "link wire unused on one side", "board %s net %s" % (b, net))
if not fails:
    say("PASS", "every net has at least two pins; every link wire is used on both boards", "%d + %d nets" % (len(NA), len(NB)))

# 2 --- stated package rules, applied to the whole parts list
RULES = {  # rule -> (predicate on footprint name, does this revision claim the rule?)
    "no SOT packages": (lambda fp: "SOT" in fp, True),
    "no chip-scale (DSBGA/WCSP) packages": (lambda fp: "DSBGA" in fp or "BGA" in fp, False),
    "no ball pitch under 0.4 mm": (lambda fp: any(p in fp for p in ("P0.35mm", "P0.3mm")), True),
}
for rule, (pred, claimed) in RULES.items():
    hit = sorted({"%s %s (%s)" % (b, ref, val) for b in BOARDS for sym, fp, ref, val, _ in parts(b) if pred(fp)})
    if claimed:
        say("FAIL" if hit else "PASS", "rule claimed: " + rule, ", ".join(hit) or "no part breaks it")
    else:
        say("INFO", "rule NOT claimed: " + rule, "parts that would break it: " + (", ".join(hit) or "none")
            + ". Do not give this as a reason to reject another part.")

# 3 --- one switching FET per function
fets = [(b, ref, pn["1"]) for b in BOARDS for sym, fp, ref, val, pn in parts(b) if "FemtoFET" in fp]
gates = collections.Counter(g for _, _, g in fets)
dup = [g for g, c in gates.items() if c > 1]
say("FAIL" if dup else "PASS", "one FET per switched signal", "FETs: %s" % ", ".join("%s.%s on %s" % f for f in fets))

# 4 --- I2C buses: pull-up rail vs the rail the bus is needed to switch, and vs the devices' own supply
SWITCHED = {"MAG_PWR": "BQ"}                      # rail -> bus whose device enables it (BQ25155 EN_LS_LDO, I2C only)
ALWAYS_ON = {"VDD", "BQ_VDD"}                      # live whenever the cell is connected and the BQ25155 is out of ship mode
BUS = {"BQ": ("BQ_SDA", "BQ_SCL", "VDD"), "MAG1": ("SDA1", "SCL1", "MAG_PWR"), "MAG2": ("SDA2", "SCL2", "MAG_PWR")}
for bus, (sda, scl, dev_rail) in BUS.items():
    for line in (sda, scl):
        pulls = [(ref, [n for n in pn.values() if n != line][0]) for sym, fp, ref, val, pn in parts("A")
                 if sym == "Device:R" and line in pn.values() and fitted(val)]
        if len(pulls) != 1:
            say("FAIL", "each I2C line has exactly one pull-up", "%s: %s" % (line, pulls))
            continue
        ref, rail = pulls[0]
        if SWITCHED.get(rail) == bus:
            say("FAIL", "a bus must not be pulled up by a rail that only that bus can switch on", "%s via %s to %s" % (line, ref, rail))
        elif rail != dev_rail:
            say("FAIL", "pull-up rail equals the supply of the devices on the bus (no back-powering)", "%s pulled to %s, devices on %s" % (line, rail, dev_rail))
        else:
            say("PASS", "I2C pull-up rail is sound", "%s: %s to %s%s" % (line, ref, rail, " (always on)" if rail in ALWAYS_ON else " (same switched rail as the sensors)"))

# 5 --- each rail has one fitted source
SOURCES = {"VDD": [("U6", "TPS7A02 OUT")], "BQ_VDD": [("U5", "BQ25155 VDD")], "MAG_PWR": [("U5", "BQ25155 LS/LDO")], "PMID": [("U5", "BQ25155 PMID")]}
for sym, fp, ref, val, pn in parts("A"):
    if sym == "Device:R" and set(pn.values()) <= set(SOURCES) and len(set(pn.values())) == 2:
        a, b2 = pn.values()
        say("PASS" if not fitted(val) else "FAIL", "two regulated rails are joined only by an unfitted option link",
            "%s (%s) joins %s and %s" % (ref, val, a, b2))

# 6 --- LEDs driven straight from a pin: the LED must stay dark when the pin is off
VDD, PMID_BAT, PMID_USB = 1.8, 4.2, 4.5            # PMID follows the cell on battery; BQ25155 default regulates it to 4.5 V on USB
KNEE = {"BLUE": 2.3, "WHITE": 2.3, "GREEN": 1.7, "RED": 1.5}   # approx. forward voltage where ~1 uA flows (typical parts)
mcu = {net for net in ns["MCU"].values()}
for sym, fp, ref, val, pn in parts("A"):
    if sym == "Device:LED" and pn["2"] == "PMID":
        ser = [p for s2, f2, r2, v2, p in parts("A") if s2 == "Device:R" and pn["1"] in p.values()]
        pin_net = [n for n in ser[0].values() if n != pn["1"]][0] if ser else None
        if pin_net not in mcu:
            continue
        for mode, v_off, src in (("pin driven high", VDD, "push-pull"), ("pin left open", VDD + 0.3, "open-drain style")):
            for where, pm in (("battery", PMID_BAT), ("USB", PMID_USB)):
                bias = pm - v_off
                ok = KNEE[val] >= bias
                say("PASS" if ok else "WARN", "direct-driven LED stays dark when off",
                    "%s %s, %s, on %s: %.1f V across LED vs ~%.1f V turn-on -> %s" % (ref, val, mode, where, bias, KNEE[val], "dark" if ok else "leaks / glows"))
        say("INFO", "same LED rule applied to a red LED", "red (~1.5 V turn-on) would see %.1f V on battery with the pin off: it would stay lit" % (PMID_BAT - VDD))

# 7 --- nothing above the MCU supply reaches an MCU pin
HIGH = {"PMID", "BAT", "VBUS", "BQ_MR"}
for sym, fp, ref, val, pn in parts("A"):
    if sym in ("Device:R",) and fitted(val):
        a, b2 = pn.values()
        for hi, lo in ((a, b2), (b2, a)):
            if hi in HIGH and lo in mcu:
                say("FAIL", "no resistor path from a >1.8 V net to an MCU pin", "%s: %s -> %s" % (ref, hi, lo))
if HIGH & mcu:
    say("FAIL", "no >1.8 V net on an MCU pin", str(HIGH & mcu))
else:
    say("PASS", "no >1.8 V net is wired or pulled to an MCU pin (LED pins are covered by the LED rule)", "checked %d MCU nets" % len(mcu))

# 8 --- sleep-current budget against the stated target
TARGET_NA = 700
BUDGET = [("BQ25155 low-power mode, LDO off", 460, "datasheet typ, 1200 max"), ("TPS7A02 regulator", 25, "datasheet typ"),
          ("MSPM0 SHUTDOWN", 92, "figure quoted in the review"), ("MLX90394 x2", 0, "rail switched off"),
          ("status LEDs", 0, "pins left open"), ("battery sense divider", 0, "removed")]
base = sum(v for _, v, _ in BUDGET)
say("PASS" if base <= TARGET_NA else "FAIL", "sleep current within %d nA" % TARGET_NA,
    "%d nA: " % base + "; ".join("%s %d" % (n, v) for n, v, _ in BUDGET))
for name, extra in (("accelerometer powered down (no motion wake)", 50), ("accelerometer in 1.6 Hz wake-on-motion mode", 380)):
    tot = base + extra
    say("PASS" if tot <= TARGET_NA else "WARN", "sleep current within %d nA with %s" % (TARGET_NA, name), "%d nA" % tot)

# 9 --- datasheet decoupling present
NEED = {"VBUS": 1.0, "PMID": 22.0, "BAT": 1.0, "BQ_VDD": 2.2, "MAG_PWR": 2.2, "VDD": 1.0, "VCORE": 0.47}
have = collections.defaultdict(float)
for sym, fp, ref, val, pn in parts("A"):
    if sym == "Device:C" and "GND" in pn.values():
        net = [n for n in pn.values() if n != "GND"][0]
        v = val.lower()
        have[net] += float(v.replace("u", ".").rstrip(".")) if "u" in v else float(v.rstrip("n")) / 1000
for net, need in NEED.items():
    say("PASS" if have[net] >= need else "FAIL", "datasheet minimum capacitance on %s" % net, "%.2f uF fitted, %.2f uF required" % (have[net], need))

# 10 --- rule-check results quoted in the docs come from the files, not from memory
for b, name in (("A", "probe_sensor_A"), ("B", "probe_power_B")):
    p = os.path.join(ROOT, name, "drc.json")
    if os.path.exists(p) and SRC.startswith(HERE):
        d = json.load(open(p))
        c = collections.Counter(i["type"] for i in d.get("violations", []))
        say("FAIL" if d.get("unconnected_items") or d.get("schematic_parity") else "PASS", "board %s routed and matches the schematic" % b,
            "unconnected %d, parity %d; other rule-check items: %s" % (len(d.get("unconnected_items", [])), len(d.get("schematic_parity", [])), dict(c) or "none"))

# 12 --- shopkeeper's clear strip behind the sensors (written by keepout.py from the routed board)
ko = os.path.join(ROOT, "probe_sensor_A", "keepout.json")
if os.path.exists(ko) and SRC.startswith(HERE):
    k = json.load(open(ko))
    say("FAIL" if k["parts_inside"] else "PASS", "board A outer face: no part within %g mm of the centre line below the MCU" % k["strip_mm"],
        ", ".join(k["parts_inside"]) or "strip is clear")

# 11 --- assembly BOM: the description of each line must be the same kind of part as its footprint
bom = os.path.join(ROOT, "panel", "jlcpcb", "probe_panel_bom.csv")
if os.path.exists(bom) and SRC.startswith(HERE):
    import csv
    KIND = {"C_": ("uF", "nF"), "R_": ("%",), "LED_": ("LED",), "L_": ("uH",)}
    bad = []
    for row in list(csv.reader(open(bom, encoding="utf-8")))[1:]:
        for pre, words in KIND.items():
            if row[2].startswith(pre) and not any(w in row[0] for w in words):
                bad.append("%s described as '%s'" % (row[2], row[0]))
    say("FAIL" if bad else "PASS", "assembly BOM descriptions match their footprints", "; ".join(bad) or "all lines consistent")

print("\n".join("%-4s %s -- %s" % o for o in out))
print("FAIL %d  WARN %d" % (fails, warns))
if SRC.startswith(HERE):
    md = ["# Logic checks - rev 0.3", "", "Generated by `hardware/tools/checks.py` from the netlist. These are the checks a schematic or board rule check",
          "cannot do: whether the design agrees with its own stated rules.", "", "| Result | Rule | Detail |", "|---|---|---|"]
    md += ["| %s | %s | %s |" % o for o in out]
    md += ["", "FAIL %d, WARN %d." % (fails, warns), ""]
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    open(os.path.join(ROOT, "docs", "logic-checks.md"), "w", encoding="utf-8").write("\n".join(md))
sys.exit(1 if fails else 0)
