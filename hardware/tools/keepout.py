"""Shopkeeper's clear strip on board A: no part on the outer face within 2 mm of the centre line below the MCU.
usage (KiCad python): keepout.py  -> writes probe_sensor_A/keepout.json"""
import json, os, pcbnew
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
b = pcbnew.LoadBoard(os.path.join(ROOT, "probe_sensor_A", "probe_sensor_A.kicad_pcb"))
u1 = b.FindFootprintByReference("U1")
vmax = min(137 - pcbnew.ToMM(p.GetBoundingBox().GetBottom()) for p in u1.Pads())
bad = []
for fp in b.GetFootprints():
    if fp.IsFlipped() or fp.GetReference() == "U1":
        continue
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        u0, u1_ = pcbnew.ToMM(bb.GetLeft()) - 100, pcbnew.ToMM(bb.GetRight()) - 100
        v = 137 - pcbnew.ToMM(bb.GetCenter().y)
        if v < vmax and u0 < 2.0 and u1_ > -2.0:
            bad.append(fp.GetReference())
            break
side = {}
for ref, want in (("D5", -1), ("D6", 1)):   # right-angle IR LEDs: pad 3 sits behind the lens
    pp = {p.GetNumber(): p.GetPosition() for p in b.FindFootprintByReference(ref).Pads()}
    back = pp["3"].x - (pp["1"].x + pp["2"].x) / 2
    edge = 11.75 - abs((pp["1"].x + pp["2"].x) / 2e6 - 100)
    side[ref] = {"faces_out": bool((back > 0) != (want > 0)), "pads_to_edge_mm": round(edge, 2)}
# Screw heads (outer face) and standoffs (inner face) cover a disc round each mounting hole: no pad may sit under it.
import math
mech = json.load(open(os.path.join(os.path.dirname(__file__), "mech_v201.json")))
HEAD, MARGIN, screws, copper = mech["screw_head_radius"], 0.2, [], []
for name, proj, sx in (("A", "probe_sensor_A", 1), ("B", "probe_power_B", -1)):
    brd = b if name == "A" else pcbnew.LoadBoard(os.path.join(ROOT, proj, proj + ".kicad_pcb"))
    for fp in brd.GetFootprints():
        if fp.GetReference().startswith("H"):
            continue
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            x0, x1 = pcbnew.ToMM(bb.GetLeft()) - 100, pcbnew.ToMM(bb.GetRight()) - 100
            z0, z1 = 137 - pcbnew.ToMM(bb.GetBottom()), 137 - pcbnew.ToMM(bb.GetTop())
            for hx, hz in mech[name]["holes"]:
                hx *= sx
                gap = math.hypot(max(x0 - hx, 0, hx - x1), max(z0 - hz, 0, hz - z1)) - HEAD
                if gap < MARGIN:
                    screws.append({"board": name, "ref": fp.GetReference(), "pad": p.GetNumber(), "gap_mm": round(gap, 2)})
    # A head can cut through solder mask: only GND copper may lie under one on an outer layer (vias count on both).
    for t in brd.GetTracks():
        via = t.GetClass() == "PCB_VIA"
        if t.GetNetname() == "GND" or not (via or t.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)):
            continue
        for hx, hz in mech[name]["holes"]:
            hx *= sx
            if via:
                q, w = t.GetPosition(), t.GetWidth(pcbnew.F_Cu)
                d = math.hypot(pcbnew.ToMM(q.x) - 100 - hx, 137 - pcbnew.ToMM(q.y) - hz)
            else:
                ax, az = pcbnew.ToMM(t.GetStart().x) - 100, 137 - pcbnew.ToMM(t.GetStart().y)
                ex, ez = pcbnew.ToMM(t.GetEnd().x) - 100 - ax, 137 - pcbnew.ToMM(t.GetEnd().y) - az
                f = max(0.0, min(1.0, ((hx - ax) * ex + (hz - az) * ez) / (ex * ex + ez * ez))) if ex or ez else 0.0
                d, w = math.hypot(ax + f * ex - hx, az + f * ez - hz), t.GetWidth()
            gap = d - pcbnew.ToMM(w) / 2 - HEAD
            if gap < 0:
                copper.append({"board": name, "net": t.GetNetname(), "what": "via" if via else t.GetLayerName(), "gap_mm": round(gap, 2)})
json.dump({"strip_mm": 2.0, "below_v": round(vmax, 2), "parts_inside": sorted(bad), "side_leds": side, "screw_head_mm": HEAD, "screw_margin_mm": MARGIN, "under_screws": screws, "copper_under_screws": copper}, open(os.path.join(ROOT, "probe_sensor_A", "keepout.json"), "w"))
print("clear strip: parts inside =", sorted(bad), "side LEDs", side, "under screws", screws, "signal copper under screws", copper)
