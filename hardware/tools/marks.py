"""Add battery polarity legend to board A (J4) (run once after routing). usage: marks.py"""
import os, uuid, pcbnew
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
p = os.path.join(ROOT, "probe_sensor_A", "probe_sensor_A.kicad_pcb")
b = pcbnew.LoadBoard(p)
j = b.FindFootprintByReference("J4")
pos = {pad.GetNumber(): (pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y), pad.GetNetname()) for pad in j.Pads()}
print(pos)
t = open(p, encoding="utf-8").read()
if '(gr_text "B+"' not in t:
    add = ""
    for num, (x, y, net) in pos.items():
        add += '\t(gr_text "%s" (at %.3f %.3f 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.13))))\n' % (
            "B+" if net.endswith("BAT") else "B-", x + 1.3, y, uuid.uuid4())
    i = t.rindex(")")
    open(p, "w", encoding="utf-8").write(t[:i] + add + t[i:])
    print("legend added")
