"""Place footprints + draw outlines for the two probe boards.  usage: layout.py A|B
Board coords: u = right, v = up (mm, the Fusion X / Z of the probe; board B uses u = -X). pcb = (100+u, 137-v)."""
import math, os, sys, pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MM = pcbnew.FromMM


def P(u, v):
    return pcbnew.VECTOR2I(MM(100 + u), MM(137 - v))


OUT_A = [("A", (-9.5, 45.26), (-11.75, 45.26), (-9.5, 47.51)), ("L", (-11.75, 45.26), (-11.75, 31.97)),
         ("A", (-9.5, 31.97), (-11.75, 31.97), (-9.5, 29.72)), ("L", (-9.5, 29.72), (-6.57, 29.72)),
         ("A", (-6.57, 28.72), (-5.57, 28.72), (-6.57, 29.72)), ("L", (-5.57, 28.72), (-5.57, 27.47)),
         ("A", (-4.57, 27.47), (-4.57, 26.47), (-5.57, 27.47)), ("L", (-4.57, 26.47), (4.57, 26.47)),
         ("A", (4.57, 27.47), (5.57, 27.47), (4.57, 26.47)), ("L", (5.57, 27.47), (5.57, 28.72)),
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
 "R2": (3.5, 28.2, 90, Bk), "R3": (4.6, 28.2, 90, Bk), "R6": (-3.5, 28.2, 90, Bk),
 "R4": (3.3, 34.6, 90, Bk), "R5": (4.4, 34.6, 90, Bk), "R7": (2.0, 36.6, 0, Bk),
 "C1": (-4.3, 38.2, 0, F), "C2": (-5.45, 42.3, 90, F), "C3": (-1.2, 45.0, 0, Bk),
 "R1": (-3.0, 37.6, 0, Bk), "C4": (-1.0, 37.6, 0, Bk), "R8": (-9.4, 40.2, 90, Bk),
 "R9": (2.8, 45.6, 0, Bk), "R10": (2.8, 44.4, 0, Bk), "C8": (2.8, 43.2, 0, Bk),
 "U4": (5.3, 33.6, 0, F), "C7": (5.3, 31.7, 0, F), "R11": (5.5, 39.6, 90, Bk), "R12": (5.5, 42.3, 90, Bk),
 "D1": (-5.5, 30.5, 0, F), "D2": (-5.5, 32.0, 0, F), "R13": (-2.4, 30.6, 0, Bk), "R15": (-2.4, 31.7, 0, Bk),
 "Q1": (-4.5, 33.5, 0, F), "Q2": (-5.9, 33.5, 0, F), "R14": (-6.6, 30.6, 0, Bk), "R16": (-4.4, 30.6, 0, Bk),
 "D3": (-3.2, 46.4, 180, F), "D4": (0.8, 46.4, 0, F), "R17": (-3.2, 46.5, 0, Bk), "R18": (0.8, 46.5, 0, Bk),
 "Q3": (7.6, 38.6, 0, Bk), "R19": (9.0, 39.2, 90, Bk), "C10": (7.4, 44.2, 90, Bk),
}
PLACE_B = {
 "H1": (9.5, 31.97, 0, F), "H2": (9.5, 44.01, 0, F), "H3": (-9.5, 31.97, 0, F),
 "H4": (-6.8, 45.45, 0, F), "H5": (-6.9, 36.05, 0, F),
 "J1": (6.6, 45.49, 0, F, "origin"), "J2": (-10.2, 38.6, 90, F, "origin"), "J3": (1.0, 31.2, 90, F, "origin"),
 "U1": (-2.2, 44.6, 0, F), "C1": (-2.2, 46.5, 0, F), "C2": (-2.2, 42.7, 0, F), "R1": (-2.2, 41.6, 0, F),
 "D1": (2.2, 46.5, 0, F), "R2": (2.2, 45.3, 0, F),
 "U2": (-2.6, 38.6, 0, F), "R3": (-2.6, 39.9, 0, F), "C3": (-2.6, 37.3, 0, F),
 "D2": (2.2, 43.4, 0, F), "D3": (2.2, 41.7, 0, F), "R4": (2.2, 40.0, 0, F), "R5": (2.2, 38.5, 0, F),
 "Q1": (2.0, 37.0, 0, F), "R6": (2.2, 35.9, 0, F), "C4": (-2.6, 35.6, 0, F),
 "D4": (2.2, 34.4, 0, F), "R7": (-2.6, 34.2, 0, F), "Q2": (-0.6, 34.3, 0, F), "R8": (-2.6, 33.0, 0, F),
 "Q3": (4.4, 34.8, 0, F), "R9": (4.4, 36.0, 0, F),
 "U3": (-2.4, 41.8, 0, Bk), "L1": (0.7, 41.8, 0, Bk), "C5": (-2.4, 43.8, 0, Bk), "C6": (0.9, 43.8, 0, Bk),
}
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
        fp.SetPosition(P(u, v))
        if len(spec) < 5:
            cx, cy = pad_center(fp)
            t = P(u, v)
            fp.Move(pcbnew.VECTOR2I(t.x - cx, t.y - cy))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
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
    r.update({"min_clearance": 0.1, "min_track_width": 0.1, "min_via_diameter": 0.45, "min_through_hole_diameter": 0.3,
              "min_copper_edge_clearance": 0.2, "min_via_annular_width": 0.075, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.15})
    sev = j["board"]["design_settings"].setdefault("rule_severities", {})
    sev.update({"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore", "lib_footprint_mismatch": "ignore", "lib_footprint_issues": "ignore"})
    cls = j.setdefault("net_settings", {}).setdefault("classes", [{"name": "Default"}])
    cls[0].update({"clearance": 0.1, "track_width": 0.127, "via_diameter": 0.45, "via_drill": 0.3} if which == "A" else {"clearance": 0.15, "track_width": 0.15, "via_diameter": 0.5, "via_drill": 0.3})
    json.dump(j, open(pro, "w"), indent=2)
    print(name, "placed", len(place), "unplaced", missing)


main(sys.argv[1])
