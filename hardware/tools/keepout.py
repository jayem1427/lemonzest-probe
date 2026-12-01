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
json.dump({"strip_mm": 2.0, "below_v": round(vmax, 2), "parts_inside": sorted(bad), "side_leds": side}, open(os.path.join(ROOT, "probe_sensor_A", "keepout.json"), "w"))
print("clear strip: parts inside =", sorted(bad), "side LEDs", side)
