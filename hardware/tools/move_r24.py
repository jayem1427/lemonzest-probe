"""Rev 0.4.1: move R24 out from under the H3 screw head on the routed rev 0.4 board A and free its two connections
for the router; every other track stays. usage (KiCad python): move_r24.py  then route.py A, post.py A zones"""
import os, pcbnew
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
path = os.path.join(ROOT, "probe_sensor_A", "probe_sensor_A.kicad_pcb")
MM, T = pcbnew.FromMM, pcbnew.ToMM
NEW = (-9.8, 34.75)
b = pcbnew.LoadBoard(path)
fp = b.FindFootprintByReference("R24")
old = {p.GetNumber(): (p.GetPosition(), p.GetBoundingBox(), p.GetNetname()) for p in fp.Pads()}
tracks = list(b.GetTracks())
kill = []


def near(a, c, tol=MM(0.02)):
    return abs(a.x - c.x) <= tol and abs(a.y - c.y) <= tol


def ends(t):
    return [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]


for num, (pos, bb, net) in old.items():
    same = [t for t in tracks if t.GetNetname() == net]
    pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net and f.GetReference() != "R24"]
    front = [(t, e) for t in same if t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.F_Cu for e in ends(t) if bb.Contains(e)]
    while front:
        t, e = front.pop()
        if any(t is k for k in kill):
            continue
        kill.append(t)
        far = [q for q in ends(t) if not near(q, e)]
        if not far:
            continue
        q = far[0]
        if any(p.GetBoundingBox().Contains(q) and (t.GetClass() == "PCB_VIA" or p.IsOnLayer(t.GetLayer())) for p in pads):
            continue
        nb = [s for s in same if all(s is not k for k in kill) and any(near(x, q) for x in ends(s))]
        if len(nb) == 1:      # a plain chain link: keep walking. A junction (2 or more) or a dead end stops the walk.
            front.append((nb[0], q))
fp.SetOrientationDegrees(0)
xs, ys = [], []
for p in fp.Pads():
    xs.append(p.GetPosition().x), ys.append(p.GetPosition().y)
c = pcbnew.VECTOR2I((min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2)
fp.Move(pcbnew.VECTOR2I(MM(100 + NEW[0]) - c.x, MM(137 - NEW[1]) - c.y))
msg = [(t.GetNetname(), t.GetClass(), round(T(ends(t)[0].x) - 100, 2), round(137 - T(ends(t)[0].y), 2)) for t in kill]
for t in kill:
    b.Remove(t)
for z in list(b.Zones()):   # the pours go back in post.py after routing
    b.Remove(z)
pcbnew.SaveBoard(path, b)
print("R24 moved to", NEW, "- removed", len(msg), "track pieces:", msg)
