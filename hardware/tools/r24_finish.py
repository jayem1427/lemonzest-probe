"""Rev 0.4.1, step 2: after move_r24.py + route.py A. Turns R24 end for end, lowers R8 by 0.1 mm and lays the
IR LED net by hand so that no via or outer track of a signal sits under the H3 screw head or standoff.
usage (KiCad python): r24_finish.py  then post.py A zones"""
import os, pcbnew
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
path = os.path.join(ROOT, "probe_sensor_A", "probe_sensor_A.kicad_pcb")
MM = pcbnew.FromMM
P = lambda u, v: pcbnew.VECTOR2I(MM(100 + u), MM(137 - v))
VIA = (-9.75, 35.16)
LAY = [("Net-(D5-A)", pcbnew.F_Cu, [(-10.62, 34.75), (-10.21, 35.16), VIA]),
       ("Net-(D5-A)", pcbnew.B_Cu, [VIA, (-9.75, 35.7), (-9.91, 36.25)]),
       ("/PMID", pcbnew.F_Cu, [(-6.87, 35.40), (-8.97, 35.40), (-8.97, 34.75)])]
b = pcbnew.LoadBoard(path)
r24, r8 = b.FindFootprintByReference("R24"), b.FindFootprintByReference("R8")
zones = list(b.Zones())
near = lambda q, u, v: abs(pcbnew.ToMM(q.x) - 100 - u) < 0.03 and abs(137 - pcbnew.ToMM(q.y) - v) < 0.03
kill = [t for t in b.GetTracks() if t.GetNetname() == "Net-(D5-A)"]
kill += [t for t in b.GetTracks() if t.GetNetname() == "/PMID" and t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.F_Cu
         and (near(t.GetStart(), -9.98, 35.40) or near(t.GetEnd(), -9.98, 35.40))]
assert len(kill) == 8, len(kill)
new = []
for name, layer, pts in LAY:
    for a, c in zip(pts, pts[1:]):
        s = pcbnew.PCB_TRACK(b)
        s.SetStart(P(*a)), s.SetEnd(P(*c)), s.SetWidth(MM(0.127)), s.SetLayer(layer), s.SetNet(b.FindNet(name))
        new.append(s)
v = pcbnew.PCB_VIA(b)
v.SetPosition(P(*VIA)), v.SetDrill(MM(0.3)), v.SetWidth(pcbnew.F_Cu, MM(0.45)), v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
v.SetNet(b.FindNet("Net-(D5-A)"))
new.append(v)
xs = [p.GetPosition().x for p in r24.Pads()]
ys = [p.GetPosition().y for p in r24.Pads()]
r24.Rotate(pcbnew.VECTOR2I(sum(xs) // 2, sum(ys) // 2), pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
r8.Move(pcbnew.VECTOR2I(0, MM(0.1)))
for t in kill:
    b.Remove(t)
for t in new:
    b.Add(t)
for z in zones:
    b.Remove(z)
pcbnew.SaveBoard(path, b)
print("R24 turned, R8 lowered 0.1 mm, removed", len(kill), "track pieces, added", len(new))
