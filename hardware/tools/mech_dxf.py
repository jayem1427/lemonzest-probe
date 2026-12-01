"""Write a DXF per board for anyone laying the boards out by hand: outline, mounting holes, magnetometer centres,
keep-outs. Coordinates are mm in the probe's Fusion X / Z frame (board B is drawn from its own outer face, x = -X).
usage: mech_dxf.py  -> docs/mech/board_A.dxf, docs/mech/board_B.dxf"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
lay = open(os.path.join(HERE, "layout.py"), encoding="utf-8").read()
ns = {}
exec(lay[lay.index("OUT_A = "):lay.index("BGA_VIAS")], ns)
HOLE_R = 1.1          # M2 clearance, as modelled
SENSOR = {"U2": "lower magnetometer", "U3": "upper magnetometer"}


def ent(kind, layer, **kv):
    codes = {"x1": 10, "y1": 20, "x2": 11, "y2": 21, "r": 40, "a0": 50, "a1": 51, "h": 40, "text": 1}
    s = ["0", kind, "8", layer]
    for k, v in kv.items():
        s += [str(codes[k]), ("%.4f" % v) if not isinstance(v, str) else v]
    return s


def board(name, outline, place, sensors):
    e = []
    for seg in outline:
        if seg[0] == "L":
            e += ent("LINE", "OUTLINE", x1=seg[1][0], y1=seg[1][1], x2=seg[2][0], y2=seg[2][1])
        else:
            c, a, b = seg[1], seg[2], seg[3]
            r = math.hypot(a[0] - c[0], a[1] - c[1])
            a0 = math.degrees(math.atan2(a[1] - c[1], a[0] - c[0])) % 360
            a1 = math.degrees(math.atan2(b[1] - c[1], b[0] - c[0])) % 360
            if (a1 - a0) % 360 > 180:
                a0, a1 = a1, a0
            e += ent("ARC", "OUTLINE", x1=c[0], y1=c[1], r=r, a0=a0, a1=a1)
    for ref, spec in sorted(place.items()):
        if ref.startswith("H"):
            e += ent("CIRCLE", "HOLES", x1=spec[0], y1=spec[1], r=HOLE_R)
    for ref, label in sensors.items():
        u, v = place[ref][:2]
        e += ent("LINE", "SENSORS", x1=u - 1.0, y1=v, x2=u + 1.0, y2=v)
        e += ent("LINE", "SENSORS", x1=u, y1=v - 1.0, x2=u, y2=v + 1.0)
        e += ent("TEXT", "SENSORS", x1=u + 1.3, y1=v - 0.3, h=0.6, text="%s %s (inner face)" % (ref, label))
    if name == "A":
        # shopkeeper's clear strip on the outer face and the stylus axis
        e += ent("LINE", "KEEPOUT", x1=-2.0, y1=27.22, x2=-2.0, y2=38.9)
        e += ent("LINE", "KEEPOUT", x1=2.0, y1=27.22, x2=2.0, y2=38.9)
        e += ent("TEXT", "KEEPOUT", x1=-1.9, y1=36.0, h=0.5, text="outer face: no parts")
    out = ["0", "SECTION", "2", "ENTITIES"] + e + ["0", "ENDSEC", "0", "EOF"]
    d = os.path.join(ROOT, "docs", "mech")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "board_%s.dxf" % name)
    open(p, "w", encoding="ascii").write("\n".join(out) + "\n")
    print(p, len(e) // 2, "codes")


board("A", ns["OUT_A"], ns["PLACE_A"], SENSOR)
board("B", ns["OUT_B"], ns["PLACE_B"], {})
