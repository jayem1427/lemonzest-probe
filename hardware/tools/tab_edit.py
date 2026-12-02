"""Hand edit of the tab on board A: clear the front copper for the wordmark. usage (KiCad python): tab_edit.py"""
import math, os, pcbnew
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
path = os.path.join(ROOT, "probe_sensor_A", "probe_sensor_A.kicad_pcb")
b = pcbnew.LoadBoard(path)
T, MM = pcbnew.ToMM, pcbnew.FromMM
P = lambda u, v: pcbnew.VECTOR2I(MM(100 + u), MM(137 - v))
uv = lambda p: (T(p.x) - 100, 137 - T(p.y))
near = lambda a, c: math.hypot(a[0] - c[0], a[1] - c[1]) < 0.03
VIA = (-2.2, 28.9)
TRACKS = list(b.GetTracks()); KILL = []

def drop(layer, net, a, c):
    for t in TRACKS:
        if t.GetClass() != "PCB_VIA" and b.GetLayerName(t.GetLayer()) == layer and t.GetNetname().lstrip("/") == net:
            s, e = uv(t.GetStart()), uv(t.GetEnd())
            if (near(s, a) and near(e, c)) or (near(s, c) and near(e, a)):
                KILL.append(t); return
    raise SystemExit("not found: %s %s %s %s" % (layer, net, a, c))

def add(layer, net, *pts):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(0.127))
        t.SetLayer(b.GetLayerID(layer)); t.SetNetCode(b.GetNetcodeFromNetname(net if net == "GND" else "/" + net)); b.Add(t)

for t in TRACKS:
    if t.GetClass() == "PCB_VIA":
        p, n = uv(t.GetPosition()), t.GetNetname().lstrip("/")
        if n == "MAG_PWR" and near(p, (-0.36, 29.0)): KILL.append(t)
        if n == "MAG1_INT" and near(p, (-1.52, 28.2)): t.SetPosition(P(*VIA))
drop("F.Cu", "MAG_PWR", (-0.36, 29.0), (1.56, 29.0)); drop("F.Cu", "MAG_PWR", (1.56, 29.0), (2.53, 29.97))
drop("B.Cu", "MAG_PWR", (0.0, 28.2), (0.0, 28.64)); drop("B.Cu", "MAG_PWR", (0.0, 28.64), (-0.36, 29.0)); drop("B.Cu", "MAG_PWR", (-0.36, 29.0), (-0.88, 29.51))
drop("B.Cu", "GND", (0.5, 28.2), (0.5, 28.1)); drop("B.Cu", "GND", (0.5, 28.1), (0.21, 27.81)); drop("B.Cu", "GND", (0.21, 27.81), (-3.98, 27.81)); drop("B.Cu", "GND", (-3.98, 27.81), (-5.10, 28.93))
drop("In2.Cu", "MAG1_INT", (-1.52, 28.4), (-1.52, 28.2)); drop("In2.Cu", "MAG1_INT", (-0.53, 29.39), (-1.52, 28.4))
add("B.Cu", "GND", (0.5, 28.2), (0.5, 27.8), (0.2, 27.5), (-3.67, 27.5), (-5.10, 28.93))
add("B.Cu", "MAG_PWR", (0.0, 28.2), (0.0, 27.89), (-0.11, 27.78), (-3.4, 27.78), (-4.01, 28.39), (-4.01, 28.6))
add("F.Cu", "MAG_PWR", (-1.3, 29.51), (-1.06, 29.75), (2.31, 29.75), (2.53, 29.97))
v = pcbnew.PCB_VIA(b); v.SetPosition(P(-1.3, 29.51)); v.SetWidth(pcbnew.F_Cu, MM(0.45)); v.SetDrill(MM(0.3))
v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNetCode(b.GetNetcodeFromNetname("/MAG_PWR")); b.Add(v)
add("B.Cu", "MAG1_INT", (VIA[0], 28.2), VIA)
add("In2.Cu", "MAG1_INT", VIA, (-0.9, 28.9), (-0.53, 29.27), (-0.53, 29.39))
for t in KILL: b.Remove(t)
pcbnew.SaveBoard(path, b)
print("tab edited")
