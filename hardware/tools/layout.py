"""Place footprints + draw outlines for the two probe boards.  usage: layout.py A|B
Board coords: u = right, v = up (mm, the Fusion X / Z of the probe; board B uses u = -X). pcb = (100+u, 137-v)."""
import math, os, sys, pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MM = pcbnew.FromMM


def P(u, v):
    return pcbnew.VECTOR2I(MM(100 + u), MM(137 - v))


OUT_A = [("A", (-9.5, 45.26), (-11.75, 45.26), (-9.5, 47.51)), ("L", (-11.75, 45.26), (-11.75, 31.97)),
         ("A", (-9.5, 31.97), (-11.75, 31.97), (-9.5, 29.72)), ("L", (-9.5, 29.72), (-6.57, 29.72)),
         ("A", (-6.57, 28.72), (-5.57, 28.72), (-6.57, 29.72)), ("L", (-5.57, 28.72), (-5.57, 28.22)),
         ("A", (-4.57, 28.22), (-4.57, 27.22), (-5.57, 28.22)), ("L", (-4.57, 27.22), (4.57, 27.22)),
         ("A", (4.57, 28.22), (5.57, 28.22), (4.57, 27.22)), ("L", (5.57, 28.22), (5.57, 28.72)),
         ("A", (6.57, 28.72), (6.57, 29.72), (5.57, 28.72)), ("L", (6.57, 29.72), (9.5, 29.72)),
         ("A", (9.5, 31.97), (9.5, 29.72), (11.75, 31.97)), ("L", (11.75, 31.97), (11.75, 45.26)),
         ("A", (9.5, 45.26), (9.5, 47.51), (11.75, 45.26)), ("L", (9.5, 47.51), (-9.5, 47.51))]
OUT_B = [("A", (-9.5, 45.26), (-11.75, 45.26), (-9.5, 47.51)), ("L", (-11.75, 45.26), (-11.75, 31.97)),
         ("A", (-9.5, 31.97), (-11.75, 31.97), (-9.5, 29.72)), ("L", (-9.5, 29.72), (9.5, 29.72)),
         ("A", (9.5, 31.97), (9.5, 29.72), (11.75, 31.97)), ("L", (11.75, 31.97), (11.75, 45.26)),
         ("A", (9.5, 45.26), (9.5, 47.51), (11.75, 45.26)), ("L", (9.5, 47.51), (-9.5, 47.51))]

F, Bk = "F", "B"
# ref: (u, v, rot, side[, 'origin'])   default = centre of the pad bounding box
PLACE_A = {
 "H1": (9.5, 31.97, 0, F), "H2": (-9.5, 44.01, 0, F), "H3": (-9.5, 31.97, 0, F),
 "U1": (-1.9, 41.8, 0, F), "J1": (8.07, 40.9, 90, F, "origin"), "J2": (-6.6, 45.49, 0, F, "origin"),
 "SW1": (-9.95, 38.0, 90, F), "J3": (-5.0, 33.9, 0, Bk),
 "U2": (0, 29.0, 0, Bk), "U3": (0, 34.6, 0, Bk), "C5": (2.0, 29.0, 90, Bk), "C6": (2.0, 34.6, 90, Bk),
 "R2": (3.6, 28.45, 0, Bk), "R3": (3.6, 29.45, 0, Bk), "R6": (-3.5, 28.6, 0, Bk),
 "R4": (0.4, 41.0, 90, Bk), "R5": (1.5, 41.0, 90, Bk), "R7": (2.6, 41.0, 90, Bk),
 "C1": (-4.3, 38.2, 0, F), "C2": (-5.45, 42.3, 90, F), "C3": (-1.2, 45.0, 0, Bk),
 "R1": (-3.0, 37.6, 0, Bk), "C4": (-1.0, 37.6, 0, Bk), "R8": (-10.0, 39.6, 0, Bk),
 "U4": (6.7, 33.9, 0, Bk), "C7": (6.7, 35.6, 0, Bk), "R14": (6.6, 31.9, 0, Bk),
 "R11": (5.5, 39.6, 90, Bk), "R12": (5.5, 42.3, 90, Bk),
 "D1": (-5.5, 30.5, 0, F), "D2": (-5.5, 32.0, 0, F), "R13": (-2.4, 30.6, 0, Bk), "R15": (-2.4, 31.7, 0, Bk),
 # rev 0.5: four wide-angle IR LEDs just above the two lower screws, one pair on each face (shopkeeper, 2026-12-02)
 "D3": (-9.9, 34.75, 0, F), "D5": (-9.9, 34.75, 0, Bk), "D4": (9.9, 34.75, 180, F), "D6": (9.9, 34.75, 180, Bk),
 "R17": (-10.0, 36.6, 0, Bk), "R24": (-10.0, 38.1, 0, Bk), "R18": (10.0, 38.8, 0, Bk), "R25": (10.0, 40.4, 0, Bk),
 "Q4": (-4.6, 46.4, 0, Bk), "R26": (-2.9, 46.4, 0, Bk),
 "Q3": (7.6, 38.6, 0, Bk), "R19": (7.6, 39.9, 0, Bk), "C10": (7.4, 44.2, 90, Bk),
 # charger + power path (new in rev 0.3)
 "U5": (3.4, 33.6, 0, F), "C11": (3.55, 35.5, 0, F), "R20": (5.15, 34.3, 90, F), "C15": (5.15, 32.25, 90, F),
 "C16": (3.3, 30.9, 0, F),
 "C12": (2.6, 36.0, 0, Bk), "C13": (3.9, 34.8, 0, Bk), "C14": (2.4, 32.7, 0, Bk),
 "R9": (1.2, 37.5, 0, Bk), "R10": (1.2, 38.7, 0, Bk),
 "U6": (-4.5, 36.5, 0, F), "C17": (-4.4, 35.1, 0, F), "R21": (-4.4, 33.8, 0, F),
 # rev 0.4: cell pads + unfitted protector, side-firing IR pair (lens direction is set by SIDE below)
 "J4": (-6.6, 36.6, 90, F, "origin"),
 "U7": (-4.9, 38.9, 0, Bk), "C18": (-8.25, 37.3, 270, F), "R22": (-8.25, 39.4, 270, F), "R23": (-5.2, 40.7, 90, Bk),
}
SIDE = {}   # right-angle LEDs: sign of u the lens must face (out of the board edge)
PLACE_B = {
 "H1": (9.5, 31.97, 0, F), "H2": (9.5, 44.01, 0, F), "H3": (-9.5, 31.97, 0, F),
 "H4": (-6.8, 45.45, 0, F), "H5": (-6.9, 36.05, 0, F),
 "J1": (6.6, 45.49, 0, F, "origin"), "J3": (1.0, 31.2, 90, F, "origin"),
 "D2": (2.2, 43.4, 0, F), "D3": (2.2, 41.7, 0, F), "R4": (2.2, 40.0, 0, F), "R5": (2.2, 38.5, 0, F),
 "C4": (-2.6, 41.0, 0, F),
 "Q3": (4.4, 34.8, 0, F), "R9": (4.4, 36.0, 0, F),
}
BGA_VIAS = {"U5": ("D3",)}   # balls that cannot escape on the surface: via in pad, 0.3 mm pad / 0.15 mm drill
VIA_IN_PAD = ()
TO_EP = ()


def pad_center(fp):
    xs, ys = [], []
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        xs += [bb.GetLeft(), bb.GetRight()]
        ys += [bb.GetTop(), bb.GetBottom()]
    return (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2


def main(which):
    name = "probe_sensor_A" if which == "A" else "probe_power_B"
    path = os.path.join(ROOT, name, name + ".kicad_pcb")
    import shutil
    shutil.copy(os.path.join(ROOT, name, '_fresh.kicad_pcb'), path)
    board = pcbnew.LoadBoard(path)
    for d in list(board.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts:
            board.Remove(d)
    for e in (OUT_A if which == "A" else OUT_B):
        s = pcbnew.PCB_SHAPE(board)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        if e[0] == "L":
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(P(*e[1]))
            s.SetEnd(P(*e[2]))
        else:
            c, a, b = e[1], e[2], e[3]
            r = math.hypot(a[0] - c[0], a[1] - c[1])
            bx, by = (a[0] - c[0]) + (b[0] - c[0]), (a[1] - c[1]) + (b[1] - c[1])
            n = math.hypot(bx, by)
            mid = (c[0] + r * bx / n, c[1] + r * by / n)
            s.SetShape(pcbnew.SHAPE_T_ARC)
            s.SetArcGeometry(P(*a), P(*mid), P(*b))
        board.Add(s)
    board.SetCopperLayerCount(6)
    place = PLACE_A if which == "A" else PLACE_B
    missing = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref not in place:
            missing.append(ref)
            continue
        spec = place[ref]
        u, v, rot, side = spec[:4]
        if fp.IsFlipped() != (side == Bk):
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(rot)
        if which == "A" and ref in SIDE:
            # pad 3 (mechanical) sits behind the lens: turn the part until pad 3 points into the board
            for r4 in (0, 90, 180, 270):
                fp.SetOrientationDegrees(r4)
                pp = {p.GetNumber(): p.GetPosition() for p in fp.Pads()}
                dx = pp["3"].x - (pp["1"].x + pp["2"].x) / 2
                dy = pp["3"].y - (pp["1"].y + pp["2"].y) / 2
                if abs(dx) > abs(dy) and (dx > 0) != (SIDE[ref] > 0):
                    break
        fp.SetPosition(P(u, v))
        if len(spec) < 5:
            cx, cy = pad_center(fp)
            t = P(u, v)
            fp.Move(pcbnew.VECTOR2I(t.x - cx, t.y - cy))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
    for ref, balls in (BGA_VIAS.items() if which == "A" else ()):
        for pad in board.FindFootprintByReference(ref).Pads():
            if pad.GetNumber() in balls:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pad.GetPosition())
                v.SetWidth(pcbnew.F_Cu, MM(0.3))
                v.SetDrill(MM(0.15))
                v.SetNetCode(pad.GetNetCode())
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetLocked(True)
                board.Add(v)
    if which == "A":
        u1 = board.FindFootprintByReference("U1")
        c = u1.GetPosition()
        for pad in u1.Pads():
            n = pad.GetNumber()
            if n in VIA_IN_PAD:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pad.GetPosition())
                v.SetWidth(pcbnew.F_Cu, MM(0.4))
                v.SetDrill(MM(0.2))
                v.SetNetCode(pad.GetNetCode())
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetLocked(True)
                board.Add(v)
            elif n in TO_EP:
                p = pad.GetPosition()
                dx, dy = c.x - p.x, c.y - p.y
                k = MM(0.55) / math.hypot(dx, dy)
                if abs(dx) > abs(dy):
                    e = pcbnew.VECTOR2I(int(p.x + math.copysign(MM(0.55), dx)), p.y)
                else:
                    e = pcbnew.VECTOR2I(p.x, int(p.y + math.copysign(MM(0.55), dy)))
                tr = pcbnew.PCB_TRACK(board)
                tr.SetStart(p)
                tr.SetEnd(e)
                tr.SetWidth(MM(0.2))
                tr.SetLayer(pcbnew.F_Cu)
                tr.SetNetCode(pad.GetNetCode())
                tr.SetLocked(True)
                board.Add(tr)
    pcbnew.SaveBoard(path, board)
    import re
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"\(thickness [0-9.]+\)", "(thickness 0.8)", t, count=1)
    open(path, "w", encoding="utf-8").write(t)
    import json
    pro = path.replace(".kicad_pcb", ".kicad_pro")
    j = json.load(open(pro))
    r = j.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
    r.update({"min_clearance": 0.1, "min_track_width": 0.1, "min_via_diameter": 0.3, "min_through_hole_diameter": 0.15,
              "min_copper_edge_clearance": 0.2, "min_via_annular_width": 0.075, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.15})
    sev = j["board"]["design_settings"].setdefault("rule_severities", {})
    sev.update({"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore", "lib_footprint_mismatch": "ignore", "lib_footprint_issues": "ignore"})
    cls = j.setdefault("net_settings", {}).setdefault("classes", [{"name": "Default"}])
    cls[0].update({"clearance": 0.1, "track_width": 0.127, "via_diameter": 0.45, "via_drill": 0.3} if which == "A" else {"clearance": 0.15, "track_width": 0.15, "via_diameter": 0.5, "via_drill": 0.3})
    json.dump(j, open(pro, "w"), indent=2)
    print(name, "placed", len(place), "unplaced", missing)


main(sys.argv[1])
