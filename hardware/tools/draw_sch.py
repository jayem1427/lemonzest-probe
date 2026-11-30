"""Draw the probe schematics with real wiring. usage: draw_sch.py A|B
Builds the sheet in a temp project through the KiCad MCP server (symbols), then writes wires/labels itself,
verifies every pin's net against the intended netlist, and installs the sheet into the real project."""
import json, math, os, re, shutil, subprocess, sys, uuid, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
import pins2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
src = open(os.path.join(HERE, "gen_sch.py")).read()
ns = {"os": os, "__file__": os.path.join(HERE, "gen_sch.py")}
exec(src[src.index("ROOT ="):src.index("BIG =")], ns)
RAILS = ("GND", "VDD", "VBUS")
ROTSIGN = 1  # flipped if the server's rotation sense turns out opposite
SWAP = set()  # 2-pin parts whose pin order must be reversed to match the board netlist


def g(v):
    return round(round(v / 1.27) * 1.27, 4)


def vec(d):
    d %= 360
    return {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[d]  # screen (y down)


class Sheet:
    def __init__(self, which):
        self.which = which
        self.name = "probe_sensor_A" if which == "A" else "probe_power_B"
        groups = ns["A"] if which == "A" else ns["B"]
        self.parts = {}
        for comps in groups.values():
            for (sym, fp), ref, val, nets in comps:
                self.parts[ref] = (sym, fp, val, nets)
        self.comps, self.wires, self.labels, self.glabels, self.ncs, self.texts, self.junc = {}, [], [], [], [], [], set()
        self.extra, self.npwr = [], 0
        self._pins = {}

    # ---- geometry
    def symbol_pins(self, sym):
        if sym not in self._pins:
            self._pins[sym] = {n: (float(x), float(y), int(a)) for x, y, a, nm, n in pins2.pins(sym)}
        return self._pins[sym]

    def pin(self, token):
        ref, num = token.split(".")
        sym, x, y, rot = self.comps[ref]
        px, py, a = self.symbol_pins(sym)[num]
        t = math.radians(rot)
        rx, ry = px * math.cos(t) - py * math.sin(t), px * math.sin(t) + py * math.cos(t)
        return (round(x + rx, 4), round(y - ry, 4), (a + 180 + rot) % 360)

    def P(self, p):
        if isinstance(p, str):
            return self.pin(p)
        if len(p) == 2:
            return (g(p[0]), g(p[1]), 0)
        return (round(p[0], 4), round(p[1], 4), p[2])

    def at(self, p, dist, d=None):
        x, y, dd = self.P(p)
        d = dd if d is None else d
        vx, vy = vec(d)
        return (round(x + vx * dist, 4), round(y + vy * dist, 4), d)

    # ---- primitives
    def place(self, ref, x, y, rot=0):
        sym = self.parts[ref][0]
        self.comps[ref] = (sym, g(x), g(y), rot % 360)

    def wire(self, *pts, corner="h"):
        pts = [self.P(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) > 1e-3 and abs(a[1] - b[1]) > 1e-3:
                c = (b[0], a[1]) if corner == "h" else (a[0], b[1])
                self.wires += [((a[0], a[1]), c), (c, (b[0], b[1]))]
            elif abs(a[0] - b[0]) > 1e-3 or abs(a[1] - b[1]) > 1e-3:
                self.wires.append(((a[0], a[1]), (b[0], b[1])))
        return pts[-1]

    def inline(self, ref, frm, gap=2.54, near="1", d=None):
        x, y, dd = self.P(frm)
        d = dd if d is None else d
        sym = self.parts[ref][0]
        sp = self.symbol_pins(sym)
        if ref in SWAP:
            near = [n for n in sp if n != near][0]
        far = [n for n in sp if n != near][0]
        nx, ny, _ = sp[near]
        rot = (d + 180 - round(math.degrees(math.atan2(ny, nx)))) % 360
        t = math.radians(rot)
        rx, ry = nx * math.cos(t) - ny * math.sin(t), nx * math.sin(t) + ny * math.cos(t)
        vx, vy = vec(d)
        ex, ey = x + vx * gap, y + vy * gap
        self.comps[ref] = (sym, round(ex - rx, 4), round(ey + ry, 4), rot)
        if gap:
            self.wires.append(((x, y), (round(ex, 4), round(ey, 4))))
        fx, fy, _ = self.pin(ref + "." + far)
        return (fx, fy, d)

    def pwr(self, frm, net, stub=2.54, d=None):
        x, y, dd = self.P(frm)
        d = dd if d is None else d
        nat = 270 if net == "GND" else 90
        p = (x, y, d)
        if d != nat:
            if d == (nat + 180) % 360:
                p = self.wire(p, self.at(p, 2.54, 0))
            else:
                p = self.wire(p, self.at(p, stub, d))
            p = (p[0], p[1], nat)
        q = self.wire(p, self.at(p, stub, nat))
        self.npwr += 1
        ref = "#PWR%03d" % self.npwr
        sym = "power:" + net
        self.extra.append({"symbol": sym, "reference": ref, "value": net, "position": {"x": q[0], "y": q[1]}, "rotation": 0})

    def flag(self, x, y, net):
        x, y = g(x), g(y)
        self.npwr += 1
        self.extra.append({"symbol": "power:PWR_FLAG", "reference": "#FLG%03d" % self.npwr, "value": "PWR_FLAG",
                           "position": {"x": x, "y": y}, "rotation": 0})
        self.lbl((x, y, 0), net, stub=5.08)

    def lbl(self, frm, net, stub=5.08, d=None):
        x, y, dd = self.P(frm)
        d = dd if d is None else d
        q = self.wire((x, y, d), self.at((x, y, d), stub, d)) if stub else (x, y, d)
        (self.glabels if net in RAILS else self.labels).append((net, q[0], q[1], d))

    def nc(self, token):
        x, y, _ = self.pin(token)
        self.ncs.append((x, y))

    def decap(self, ref, x, y, top, bottom="GND"):
        self.place(ref, x, y, 0)
        for num, net, d in (("1", top, 90), ("2", bottom, 270)):
            p = self.pin(ref + "." + num)
            (self.pwr if net in RAILS else self.lbl)((p[0], p[1], d), net, stub=2.54)

    def text(self, s, x, y, size=2.0):
        self.texts.append((s, g(x), g(y), size))

    # ---- output
    def junctions(self):
        ends = {}
        for a, b in self.wires:
            for p in (a, b):
                ends[p] = ends.get(p, 0) + 1
        pinpts = {}
        for ref in self.comps:
            for num in self.symbol_pins(self.comps[ref][0]):
                p = self.pin(ref + "." + num)[:2]
                pinpts[p] = pinpts.get(p, 0) + 1
        out = set()
        for p, n in ends.items():
            mid = sum(1 for a, b in self.wires if p not in (a, b) and self.on(p, a, b))
            if n + pinpts.get(p, 0) >= 3 or mid:
                out.add(p)
        return out

    @staticmethod
    def on(p, a, b):
        if abs(a[0] - b[0]) < 1e-3:
            return abs(p[0] - a[0]) < 1e-3 and min(a[1], b[1]) - 1e-3 < p[1] < max(a[1], b[1]) + 1e-3
        return abs(p[1] - a[1]) < 1e-3 and min(a[0], b[0]) - 1e-3 < p[0] < max(a[0], b[0]) + 1e-3

    def sexpr(self):
        u = lambda: str(uuid.uuid4())
        o = []
        for a, b in self.wires:
            o.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' % (a[0], a[1], b[0], b[1], u()))
        for p in self.junctions():
            o.append('\t(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))' % (p[0], p[1], u()))
        for net, x, y, d in self.labels:
            o.append('\t(label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'
                     % (net, x, y, d, "left" if d in (0, 90) else "right", u()))
        for net, x, y, d in self.glabels:
            o.append('\t(global_label "%s" (shape passive) (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s")'
                     ' (property "Intersheetrefs" "${INTERSHEET_REFS}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))))'
                     % (net, x, y, d, "left" if d in (0, 90) else "right", u()))
        for x, y in self.ncs:
            o.append('\t(no_connect (at %s %s) (uuid "%s"))' % (x, y, u()))
        for s, x, y, size in self.texts:
            o.append('\t(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s) (bold yes)) (justify left bottom)) (uuid "%s"))'
                     % (s, x, y, size, size, u()))
        return "\n".join(o) + "\n"

    def build(self):
        tmp = os.path.join(ROOT, "_sch_tmp", self.which, self.name)
        shutil.rmtree(os.path.join(ROOT, "_sch_tmp", self.which), ignore_errors=True)
        os.makedirs(tmp)
        tp = tmp.replace("\\", "/")
        sch = "%s/%s.kicad_sch" % (tp, self.name)
        comps = []
        for ref, (sym, x, y, rot) in self.comps.items():
            _, fp, val, _ = self.parts[ref]
            comps.append({"symbol": sym, "reference": ref, "value": val, "footprint": fp, "position": {"x": x, "y": y},
                          "rotation": (ROTSIGN * rot) % 360})
        missing = set(self.parts) - set(self.comps)
        assert not missing, "not placed: %s" % missing
        calls = [{"name": "create_project", "arguments": {"path": tp, "name": self.name}},
                 {"name": "register_symbol_library", "arguments": {"libraryPath": ns["LIB"], "libraryName": "ProbeLib", "scope": "project", "projectPath": tp}}]
        allc = comps + self.extra
        for i in range(0, len(allc), 25):
            calls.append({"name": "batch_add_components", "arguments": {"schematicPath": sch, "components": allc[i:i + 25]}})
        cj = os.path.join(tmp, "_calls.json")
        json.dump(calls, open(cj, "w"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "kc.py"), "call", cj, "160"], capture_output=True, text=True, encoding="utf-8")
        bad = [l for l in r.stdout.splitlines() if "ERR" in l[:6] or "ailed" in l]
        if bad:
            print("\n".join(bad)[:1500])
        t = open(sch, encoding="utf-8").read()
        t = t.replace('(paper "A4")', '(paper "A3")')
        t = re.sub(r'\(pin output (line\s+\(at [^)]*\)\s+\(length [^)]*\)\s+\(name "MISO")', r'(pin tri_state \1', t)
        i = t.rindex("(sheet_instances") if "(sheet_instances" in t else t.rindex(")")
        t = t[:i] + self.sexpr() + "\t" + t[i:]
        t = re.sub(r'(\(property "Reference" "#(?:PWR|FLG)\d+"\s+\(at [^)]*\))', r'\g<1> (hide yes)', t)
        open(sch, "w", encoding="utf-8").write(t)
        self._sch = sch
        json.dump([{"name": "autoplace_schematic_fields", "arguments": {"schematicPath": sch, "references": sorted(self.parts)}}], open(cj, "w"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "kc.py"), "call", cj, "200"], capture_output=True, text=True, encoding="utf-8")
        self.fields(sch)
        return sch

    def fields(self, sch):
        """Put reference/value of 2-pin parts beside the body instead of on top of wires."""
        t = open(sch, encoding="utf-8").read()
        for ref, (sym, x, y, rot) in self.comps.items():
            if set(self.symbol_pins(sym)) != {"1", "2"} or sym.endswith("Conn_01x02"):
                continue
            pa, pb = self.pin(ref + ".1"), self.pin(ref + ".2")
            vertical = abs(pa[0] - pb[0]) < 0.01
            pos = ((x + 2.54, y - 1.27), (x + 2.54, y + 1.27)) if vertical else ((x, y - 2.54), (x, y + 3.81))
            just = "(justify left)" if vertical else ""
            i = t.find('(property "Reference" "%s"' % ref)
            if i < 0:
                continue
            j = t.find('(property "Value"', i)
            for k, (px, py) in ((j, pos[1]), (i, pos[0])):
                a0 = t.find("(at ", k)
                a1 = t.find(")", a0)
                e0 = t.find("(effects", a1)
                e1 = t.find("(font", e0)
                t = t[:a0] + "(at %s %s 0)" % (round(px, 2), round(py, 2)) + t[a1 + 1:e0] + "(effects %s " % just + t[e1:]
        open(sch, "w", encoding="utf-8").write(t)

    def verify(self, sch):
        net = sch.replace(".kicad_sch", ".xml")
        subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", net, sch], capture_output=True)
        got = {}
        for n in ET.parse(net).getroot().iter("net"):
            for node in n.iter("node"):
                got[(node.get("ref"), node.get("pin"))] = n.get("name")
        want = {}
        errs = []
        for ref, (sym, fp, val, nets) in self.parts.items():
            for num in self.symbol_pins(sym):
                w = nets.get(num)
                have = got.get((ref, num), "")
                if w is None:
                    if have and not have.startswith("unconnected-"):
                        errs.append("%s.%s should be unconnected, is %s" % (ref, num, have))
                else:
                    want.setdefault(w, []).append((ref, num))
        from collections import Counter
        maj = {n: Counter(got.get(p, "-") for p in pins).most_common(1)[0][0] for n, pins in want.items()}
        swaps = set()
        for ref, (sym, fp, val, nets) in self.parts.items():
            if set(self.symbol_pins(sym)) == {"1", "2"} and len(nets) == 2:
                o1 = Counter(got.get(p, "-") for p in want[nets["1"]] if p[0] != ref).most_common(1)
                o2 = Counter(got.get(p, "-") for p in want[nets["2"]] if p[0] != ref).most_common(1)
                g1, g2 = got.get((ref, "1")), got.get((ref, "2"))
                if g1 != g2 and ((o1 and o1[0][0] == g2) or (o2 and o2[0][0] == g1)) and not ((o1 and o1[0][0] == g1) or (o2 and o2[0][0] == g2)):
                    swaps.add(ref)
        owner = {}
        for n, pins in want.items():
            names = set(got.get(p, "-") for p in pins)
            if len(names) != 1:
                errs.append("net %s split: %s" % (n, {p[0] + "." + p[1]: got.get(p, "-") for p in pins}))
            if n in RAILS and maj[n] != n:
                errs.append("rail %s is named %s" % (n, maj[n]))
            if maj[n] in owner:
                errs.append("nets %s and %s are shorted (%s)" % (n, owner[maj[n]], maj[n]))
            owner[maj[n]] = n
        self.netmap = {("/" + n): maj[n] for n in want}
        self.swaps = swaps
        return errs


def chain_down(S, top, parts, end, end_net, near=None):
    """vertical chain hanging from point `top`: parts in order, then a GND/rail symbol or label."""
    p = (top[0], top[1], 270)
    for i, ref in enumerate(parts):
        p = S.inline(ref, p, gap=2.54, near=(near or {}).get(ref, "1"))
    (S.pwr if end == "pwr" else S.lbl)(p, end_net, stub=2.54)
    return p


def link(S, ref, x, y):
    S.place(ref, x, y, 0)
    stub = {"VBUS": 17.78, "GND": 30.48, "VDD": 17.78}
    for n, net in ns["LINKNETS"].items():
        S.lbl("%s.%s" % (ref, n), net, stub=stub.get(net, 2.54))


def pullup(S, x, y, ref, net, rail="VDD"):
    """rail symbol (or label) on top, resistor below, signal label at the bottom."""
    if rail in RAILS:
        S.pwr((x, y, 90), rail)
    else:
        S.lbl((x, y, 90), rail, stub=2.54)
    p = S.inline(ref, (x, y, 270), gap=2.54)
    S.lbl(p, net, stub=2.54)


def fet_low(S, q, x, y, sig, rp, drain_from=None):
    """low-side FET with its drain at column x; gate label + pull-down to the left. returns drain pin."""
    S.place(q, x - 2.54, y)
    S.pwr(q + ".2", "GND")
    gl = S.wire(q + ".1", S.at(q + ".1", 12.7))
    S.lbl(gl, sig, stub=2.54)
    chain_down(S, S.at(q + ".1", 7.62), [rp], "pwr", "GND")
    if drain_from is not None:
        S.wire(drain_from, q + ".3")
    return S.pin(q + ".3")


def led_block(S, x, y, r, d, q, rp):
    """VBAT -> R -> LED -> FET -> GND at column x."""
    S.lbl((x, y, 90), "VBAT", stub=2.54)
    p = S.inline(r, (x, y, 270), gap=2.54)
    k = S.inline(d, p, gap=2.54, near="2")
    sig = S.parts[q][3]["1"]
    fet_low(S, q, x, y + 43.18, sig, rp, drain_from=k)


def ir_block(S, x, y, d1, d2, r1, r2, q, rp, c):
    S.lbl((x - 10.16, y, 180), "VBAT", stub=0)
    S.wire((x - 10.16, y), (x + 30.48, y))
    p = S.inline(r1, (x, y, 270), gap=2.54)
    k1 = S.inline(d1, p, gap=2.54, near="2")
    p = S.inline(r2, (x + 15.24, y, 270), gap=2.54)
    k2 = S.inline(d2, p, gap=2.54, near="2")
    chain_down(S, (x + 30.48, y), [c], "pwr", "GND")
    S.wire(k1, (k1[0], k1[1] + 2.54), (k2[0], k1[1] + 2.54))
    fet_low(S, q, k2[0], y + 43.18, "IR_TX", rp, drain_from=k2)


def draw_B():
    S = Sheet("B")
    S.text("LemonZest touch probe - POWER BOARD B rev 0.2 (back, battery-clip side)", 20, 16, 3)
    S.text("LINK TO BOARD A (8 wires)", 20, 30)
    link(S, "J1", 60, 50)
    # --- charger
    S.text("CHARGER  MCP73831 (DFN), 47k -> 21 mA (0.6C)", 95, 30)
    S.place("U1", 135, 60)
    a = S.wire("U1.1", S.at("U1.1", 5.08))
    b = S.wire("U1.2", S.at("U1.2", 5.08))
    S.wire(a, b)
    S.pwr((a[0], a[1], 90), "VBUS")
    c = S.wire(a, (101.6, a[1]))
    chain_down(S, c, ["C1"], "pwr", "GND")
    n = S.wire("U1.8", S.at("U1.8", 12.7))
    chain_down(S, n, ["R1"], "pwr", "GND")
    S.pwr("U1.6", "GND")
    a = S.wire("U1.3", S.at("U1.3", 5.08))
    b = S.wire("U1.4", S.at("U1.4", 5.08))
    S.wire(a, b)
    e = S.wire(a, (a[0], 44.45), (187.96, 44.45), corner="v")
    S.lbl((e[0], e[1], 0), "VBAT", stub=2.54)
    chain_down(S, (177.8, 44.45), ["C2"], "pwr", "GND")
    n1 = S.wire("U1.5", S.at("U1.5", 10.16))
    k = S.inline("D1", (n1[0], n1[1], 0), gap=5.08, near="1")
    f = S.inline("R2", k, gap=2.54)
    S.pwr(S.wire(f, S.at(f, 2.54)), "VBUS", d=90)
    S.pwr("U1.9", "GND")
    S.nc("U1.7")
    # --- battery + protection
    S.text("CELL PROTECTION  XB6042Q2SV (switch in the negative lead, 2.8 V cut-off)", 20, 105)
    S.place("J2", 40, 130, 180)
    S.lbl("J2.1", "BAT_N", stub=5.08)
    S.lbl("J2.2", "VBAT", stub=5.08)
    S.place("U2", 130, 130)
    node = S.wire("U2.1", S.at("U2.1", 10.16))
    f = S.inline("R3", node, gap=2.54)
    S.lbl(f, "VBAT", stub=2.54)
    chain_down(S, node, ["C3"], "lbl", "BAT_N")
    S.lbl("U2.2", "BAT_N", stub=2.54)
    S.lbl("U2.3", "BAT_N", stub=2.54)
    S.lbl("U2.5", "BAT_N", stub=2.54)
    v = S.wire("U2.4", S.at("U2.4", 7.62))
    S.pwr(v, "GND")
    # --- buck
    S.text("1.8 V BUCK  TPS62840 (60 nA Iq, VSET = GND -> 1.8 V)", 95, 190)
    S.place("U3", 135, 215)
    v = S.wire("U3.B1", S.at("U3.B1", 7.62))
    e = S.wire("U3.C1", S.at("U3.C1", 7.62))
    S.wire(v, e)
    c5 = S.wire(v, (v[0] - 7.62, v[1], 180))
    chain_down(S, (c5[0], c5[1]), ["C5"], "pwr", "GND")
    S.lbl((c5[0], c5[1], 180), "VBAT", stub=5.08)
    S.pwr("U3.C2", "GND")
    f = S.inline("L1", "U3.B2", gap=5.08)
    n = S.wire(f, S.at(f, 5.08))
    S.pwr((n[0], n[1], 90), "VDD")
    n2 = S.wire(n, S.at(n, 10.16))
    chain_down(S, n2, ["C6"], "pwr", "GND")
    vo = S.wire("U3.A2", S.at("U3.A2", 2.54))
    S.wire(vo, (n[0], vo[1], 0))
    S.wire((n[0], vo[1], 0), (n[0], n[1], 0))
    S.pwr("U3.A1", "GND")
    # --- IR + status
    S.text("IR TRANSMIT 2x 940 nm + STATUS LED (outer face), FemtoFET low-side switches", 215, 30)
    ir_block(S, 241.3, 44.45, "D2", "D3", "R4", "R5", "Q1", "R6", "C4")
    led_block(S, 330.2, 44.45, "R7", "D4", "Q2", "R8")
    # --- wired output
    S.text("WIRED TEST OUTPUT  open-drain FemtoFET", 215, 150)
    d = fet_low(S, "Q3", 256.54, 185.42, "TRIG_OUT", "R9")
    S.place("J3", 289.56, 170.18)
    S.wire(d, (d[0], S.pin("J3.1")[1]), "J3.1")
    S.lbl("J3.2", "GND", stub=2.54)
    S.lbl("J3.3", "VBUS", stub=15.24)
    # --- mechanical + flags
    S.text("MOUNTING (H1-H3 standoffs, H4-H5 battery clip screws)", 20, 190)
    for i, h in enumerate(("H1", "H2", "H3", "H4", "H5")):
        S.place(h, 30 + i * 15, 205)
    S.text("ERC power flags", 20, 230)
    for i, n in enumerate(("VBUS", "GND", "VDD")):
        S.flag(30 + i * 22, 245, n)
    return S


def sensor(S, ref, n, cx, cy, cap):
    S.place(ref, cx, cy)
    for pin, net in ((1, "SDA%d" % n), (2, "SCL%d" % n), (6, "MAG%d_INT" % n)):
        S.lbl("%s.%d" % (ref, pin), net)
    v = S.wire(ref + ".5", S.at(ref + ".5", 7.62))
    S.lbl((v[0], v[1], 90), "MAG_PWR", stub=5.08)
    c = S.wire(v, (v[0] + 12.7, v[1], 0))
    chain_down(S, c, [cap], "pwr", "GND")
    g1 = S.wire(ref + ".4", S.at(ref + ".4", 2.54))
    g2 = S.wire(ref + ".3", S.at(ref + ".3", 2.54))
    S.wire(g1, g2)
    S.pwr((g2[0], g2[1], 270), "GND")


def draw_A():
    S = Sheet("A")
    S.text("LemonZest touch probe - SENSOR BOARD A rev 0.2 (front, sensors on inner face)", 20, 16, 3)
    # ---------------- MCU
    S.text("MCU  MSPM0G3519 (VQFN-32; G3507 fits too), 1.8 V, SWD", 150, 36)
    S.place("U1", 215.9, 88.9)
    nets = S.parts["U1"][3]
    for pin in S.symbol_pins(S.parts["U1"][0]):
        net = nets.get(pin)
        if net is None:
            S.nc("U1." + pin)
        else:
            S.lbl("U1." + pin, net)
    for i, (c, net) in enumerate((("C1", "VDD"), ("C2", "VDD"), ("C3", "VCORE"))):
        S.decap(c, 177.8 + 12.7 * i, 149.86, net)
    S.text("RESET", 225, 136)
    pullup(S, 233.68, 147.32, "R1", "NRST")
    S.decap("C4", 248.92, 157.48, "NRST")
    # ---------------- zero button
    S.text("ZERO BUTTON (held at reset = serial bootloader)", 20, 36)
    p0 = (38.1, 55.88, 0)
    S.pwr((p0[0], p0[1], 90), "VDD")
    f = S.inline("SW1", p0, gap=2.54)
    n = S.wire(f, S.at(f, 5.08))
    chain_down(S, n, ["R8"], "pwr", "GND")
    S.lbl(n, "BTN_ZERO", stub=7.62)
    # ---------------- battery sense
    S.text("BATTERY SENSE  10M / 4M7 (0.29 uA)", 20, 88)
    T = (38.1, 101.6)
    S.lbl((T[0], T[1], 90), "VBAT", stub=2.54)
    p = S.inline("R9", (T[0], T[1], 270), gap=0)
    n = S.wire(p, S.at(p, 2.54))
    p = S.inline("R10", n, gap=2.54)
    S.pwr(p, "GND")
    m = S.wire((n[0], n[1], 0), (n[0] + 12.7, n[1], 0))
    chain_down(S, m, ["C8"], "pwr", "GND")
    S.lbl((m[0], m[1], 0), "VBAT_SENSE")
    # ---------------- debug
    S.text("SWD  Tag-Connect TC2030-NL (pads only)", 95, 88)
    S.place("J3", 121.92, 119.38)
    S.pwr("J3.1", "VDD")
    S.pwr("J3.5", "GND")
    for pin, net in (("2", "SWDIO"), ("3", "NRST"), ("4", "SWCLK")):
        S.lbl("J3." + pin, net)
    S.nc("J3.6")
    # ---------------- LEDs + IR
    S.text("STATUS LEDS (battery fed)", 20, 180)
    led_block(S, 45.72, 190.5, "R13", "D1", "Q1", "R14")
    led_block(S, 83.82, 190.5, "R15", "D2", "Q2", "R16")
    S.text("IR TRANSMIT  2x 940 nm", 105, 180)
    ir_block(S, 124.46, 190.5, "D3", "D4", "R17", "R18", "Q3", "R19", "C10")
    # ---------------- magnetometers
    S.text("MAGNETOMETERS  2x MLX90394 (0x10), one I2C bus each, fed from a 20 mA pin", 290, 30)
    sensor(S, "U2", 1, 317.5, 55.88, "C5")
    sensor(S, "U3", 2, 317.5, 93.98, "C6")
    for i, (r, net) in enumerate((("R2", "SDA1"), ("R3", "SCL1"), ("R6", "MAG1_INT"), ("R4", "SDA2"), ("R5", "SCL2"), ("R7", "MAG2_INT"))):
        pullup(S, 365.76 + 12.7 * (i % 3), 49.53 + 38.1 * (i // 3), r, net, rail="MAG_PWR")
    # ---------------- accelerometer
    S.text("WAKE ACCELEROMETER  LIS2DW12 (SPI)", 290, 128)
    cx, cy = 325.12, 154.94
    S.place("U4", cx, cy)
    for pin, net in ((2, "ACC_CS"), (4, "MOSI"), (3, "MISO"), (1, "SCK"), (12, "ACC_INT1")):
        S.lbl("U4.%d" % pin, net)
    S.nc("U4.11")
    S.pwr("U4.5", "GND")
    S.pwr("U4.6", "GND")
    t1 = S.wire("U4.9", S.at("U4.9", 2.54))
    t2 = S.wire("U4.10", S.at("U4.10", 2.54))
    S.wire(t1, t2)
    S.pwr((t1[0], t1[1], 90), "VDD")
    e = S.wire((t2[0], t2[1], 0), (cx + 38.1, t2[1], 0))
    chain_down(S, e, ["C7"], "pwr", "GND")
    # ---------------- USB
    S.text("USB-C  charging only (no data)", 290, 186)
    S.place("J1", 309.88, 229.87)
    rail_y = 204.47
    v = S.wire("J1.A4", S.at("J1.A4", 10.16))
    r = S.wire(v, (v[0], rail_y, 90), corner="v")
    S.pwr((r[0], rail_y, 90), "VBUS")
    f1 = S.inline("R11", "J1.A5", gap=5.08)
    f2 = S.inline("R12", "J1.B5", gap=15.24)
    e1 = S.wire(f1, (355.6, f1[1], 0))
    e2 = S.wire(f2, (355.6, f2[1], 0))
    S.wire(e1, e2)
    S.pwr((e2[0], e2[1], 270), "GND")
    for pn in ("A6", "A7", "B6", "B7", "A8", "B8"):
        S.nc("J1." + pn)
    g1 = S.wire("J1.A1", S.at("J1.A1", 2.54))
    sh = S.wire("J1.SH", S.at("J1.SH", 2.54))
    S.wire(sh, g1)
    S.pwr(g1, "GND")
    # ---------------- link, mechanical, flags
    S.text("LINK TO BOARD B (8 wires)", 365, 186)
    link(S, "J2", 401.32, 209.55)
    S.text("MOUNTING", 172, 262)
    for i, h in enumerate(("H1", "H2", "H3")):
        S.place(h, 180 + i * 12, 272)
    S.text("ERC power flags", 172, 200)
    for i, n in enumerate(("VDD", "GND", "VBUS", "VBAT")):
        S.flag(180 + i * 17.78, 215, n)
    return S


if __name__ == "__main__":
    draw = draw_B if sys.argv[1] == "B" else draw_A
    for attempt in range(3):
        S = draw()
        sch = S.build()
        errs = S.verify(sch)
        if not S.swaps:
            break
        SWAP ^= S.swaps
        print("reversing pin order on", sorted(S.swaps))
    print(S.name, "errors:", len(errs))
    print(chr(10).join(errs[:40]))
    json.dump(S.netmap, open(os.path.join(ROOT, "_sch_tmp", "netmap_%s.json" % sys.argv[1]), "w"), indent=1)
    if not errs and "--install" in sys.argv:
        dst = os.path.join(ROOT, S.name, S.name + ".kicad_sch")
        shutil.copy(sch, dst)
        print("installed", dst)
