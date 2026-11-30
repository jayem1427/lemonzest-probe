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
 "U1": (0, 29.0, 270, Bk), "U2": (0, 34.6, 270, Bk),
 "C1": (-3.2, 28.4, 90, Bk), "C2": (3.2, 28.4, 90, Bk), "C3": (-3.2, 34.6, 90, Bk), "C4": (3.2, 34.6, 90, Bk),
 "C5": (6.5, 31.0, 0, Bk),
 "J1": (8.85, 40.9, 90, F, "origin"), "U3": (-1.9, 41.8, 0, F),
 "C6": (2.3, 43.9, 90, F), "C7": (2.3, 41.9, 90, F), "C9": (2.3, 39.9, 90, F),
 "C8": (-4.0, 37.3, 0, F), "C10": (-1.9, 37.3, 0, F), "R1": (0.2, 37.3, 0, F),
 "D3": (-3.2, 46.3, 180, F), "D4": (0.8, 46.3, 0, F),
 "SW1": (-9.95, 38.0, 90, F),
 "D1": (-3.5, 32.3, 90, F), "D2": (-5.3, 32.3, 90, F), "R8": (-4.0, 34.5, 0, F), "R9": (-4.0, 35.6, 0, F),
 "U4": (5.0, 33.0, 0, F), "C11": (5.0, 30.9, 0, F), "R2": (4.6, 39.4, 0, Bk), "R3": (4.6, 40.6, 0, Bk),
 "J2": (-6.6, 45.49, 0, F, "origin"),
 "Q1": (-1.9, 41.8, 0, Bk), "R10": (-3.2, 46.3, 0, Bk), "R11": (0.8, 46.3, 0, Bk), "C14": (6.0, 34.6, 0, Bk),
 "R12": (6.6, 41.8, 0, Bk), "R6": (-9.6, 35.2, 0, Bk), "R7": (-7.4, 35.2, 0, Bk),
 "C13": (-5.2, 35.4, 0, Bk), "R4": (6.6, 39.4, 0, Bk), "R5": (6.6, 40.6, 0, Bk), "C12": (4.6, 41.8, 0, Bk),
 "TP1": (4.8, 32.6, 0, Bk), "TP2": (6.4, 32.6, 0, Bk), "TP3": (-4.8, 32.6, 0, Bk),
 "TP4": (-6.4, 32.6, 0, Bk), "TP5": (-4.8, 31.0, 0, Bk), "TP6": (4.8, 31.0, 0, Bk),
}
PLACE_B = {
 "H1": (9.5, 31.97, 0, F), "H2": (9.5, 44.01, 0, F), "H3": (-9.5, 31.97, 0, F),
 "H4": (-6.8, 45.45, 0, F), "H5": (-6.9, 36.05, 0, F),
 "J1": (6.6, 45.49, 0, F, "origin"), "J2": (-10.2, 38.6, 90, F, "origin"), "J3": (1.0, 31.2, 90, F, "origin"),
 "U1": (-2.6, 45.3, 0, F), "U2": (-2.6, 41.6, 0, F), "U3": (-2.6, 37.9, 0, F), "Q2": (-2.6, 34.2, 0, F),
 "D2": (1.7, 46.4, 0, F), "D3": (1.7, 44.7, 0, F), "D4": (1.7, 43.0, 0, F), "D1": (1.7, 41.3, 0, F),
 "Q1": (1.6, 38.6, 0, F), "Q3": (1.6, 34.9, 0, F),
 "R6": (4.2, 45.6, 90, F), "R7": (4.2, 42.6, 90, F), "R9": (4.2, 39.9, 90, F), "R2": (4.2, 37.8, 90, F),
 "Q4": (10.0, 38.0, 90, F),
 "C1": (-2.6, 46.2, 0, Bk), "C2": (-2.6, 44.9, 0, Bk), "R1": (-0.4, 46.2, 0, Bk), "R3": (4.0, 41.2, 90, Bk),
 "R4": (-2.6, 42.6, 0, Bk), "C3": (-2.6, 41.3, 0, Bk), "R5": (-0.4, 42.0, 0, Bk),
 "C4": (-2.6, 38.6, 0, Bk), "C5": (-2.6, 37.3, 0, Bk), "C6": (2.2, 46.0, 0, Bk),
 "R8": (1.8, 36.2, 0, Bk), "R10": (4.0, 38.6, 90, Bk), "R11": (4.0, 36.4, 90, Bk),
}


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
    if which == "A":
        board.SetCopperLayerCount(4)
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
    pcbnew.SaveBoard(path, board)
    import re
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"\(thickness [0-9.]+\)", "(thickness %s)" % ("0.8" if which == "A" else "0.6"), t, count=1)
    open(path, "w", encoding="utf-8").write(t)
    import json
    pro = path.replace(".kicad_pcb", ".kicad_pro")
    j = json.load(open(pro))
    r = j.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
    r.update({"min_clearance": 0.127, "min_track_width": 0.127, "min_via_diameter": 0.5, "min_through_hole_diameter": 0.3,
              "min_copper_edge_clearance": 0.2, "min_via_annular_width": 0.1, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.2})
    sev = j["board"]["design_settings"].setdefault("rule_severities", {})
    sev.update({"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore", "lib_footprint_mismatch": "ignore", "lib_footprint_issues": "ignore"})
    cls = j.setdefault("net_settings", {}).setdefault("classes", [{"name": "Default"}])
    cls[0].update({"clearance": 0.127, "track_width": 0.127, "via_diameter": 0.45, "via_drill": 0.25} if which == "A" else {"clearance": 0.15, "track_width": 0.15, "via_diameter": 0.55, "via_drill": 0.3})
    if which == "A":
        r.update({"min_via_diameter": 0.4, "min_through_hole_diameter": 0.2})
    json.dump(j, open(pro, "w"), indent=2)
    print(name, "placed", len(place), "unplaced", missing)


main(sys.argv[1])
