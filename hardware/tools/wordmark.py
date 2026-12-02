"""Put the gold wordmark into board A's fabrication data: a solid GND copper block on the front of the tab and
letter-shaped solder-mask openings over it (ENIG plates the exposed copper). usage (KiCad python): wordmark.py"""
import os, pcbnew
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
path = os.path.join(ROOT, "probe_sensor_A", "probe_sensor_A.kicad_pcb")
src = open(os.path.join(os.path.dirname(__file__), "silk_mockup.py")).read()
ns = {"__file__": os.path.join(os.path.dirname(__file__), "silk_mockup.py")}
exec(src[:src.index("def rects(")], ns)
PX, MM = ns["PX"], pcbnew.FromMM
from PIL import ImageFilter
import math
TEXT, LEFT = "lemonzest", -1.75       # left end of the letters: the one via that must stay on the tab sits left of it
BASE = 28.05                            # bottom of the letters: the body's bottom ring hides the board below z = 28.0
GROW = 0.1                              # copper is this much larger than the mask opening all round
VIAS = ((-2.2, 28.9), (-1.3, 29.51))   # vias that stay on the tab; copper keeps 0.1 mm from their 0.45 mm pads
TAB = (-5.7, 5.7, 27.0, 29.7)           # earlier wordmark shapes in here are replaced

def fit(cap):
    img = ns["text_bitmap"](TEXT, cap)
    k = int(round(GROW / PX))
    big = Image_expand(img, k).filter(ImageFilter.MaxFilter(2 * k + 1))
    w, h = img.size
    u0, vtop = LEFT, BASE + h * PX
    px = big.load()
    near = min(math.hypot(u0 + (x - k + 0.5) * PX - vu, vtop - (y - k + 0.5) * PX - vv)
               for y in range(big.size[1]) for x in range(big.size[0]) if px[x, y] > 127 for vu, vv in VIAS)
    return img, big, k, u0, vtop, near

def Image_expand(img, k):
    from PIL import Image
    o = Image.new("L", (img.size[0] + 2 * k, img.size[1] + 2 * k), 0)
    o.paste(img, (k, k))
    return o

CAP = 1.3
while True:
    img, big, k, u0, vtop, near = fit(CAP)
    if near >= 0.225 + 0.1 + 0.02:
        break
    CAP -= 0.05
    assert CAP > 0.8, "no legible size clears the vias"

b = pcbnew.LoadBoard(path)
uv = lambda p: (pcbnew.ToMM(p.x) - 100, 137 - pcbnew.ToMM(p.y))
old = []
for d in b.GetDrawings():
    if d.GetClass() == "PCB_SHAPE" and d.GetLayer() in (pcbnew.F_Mask, pcbnew.F_Cu):
        u, v = uv(d.GetStart())
        if TAB[0] <= u <= TAB[1] and TAB[2] <= v <= TAB[3]:
            old.append(d)
for d in old:
    b.Remove(d)

def rect(layer, u0, v0, u1, v1, net=None):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT)
    s.SetStart(pcbnew.VECTOR2I(MM(100 + u0), MM(137 - v1))); s.SetEnd(pcbnew.VECTOR2I(MM(100 + u1), MM(137 - v0)))
    s.SetFilled(True); s.SetWidth(0); s.SetLayer(layer)
    if net is not None:
        s.SetNetCode(net)
    b.Add(s)

def runs(im, layer, du, dv, net=None):
    w, h = im.size
    px = im.load()
    n = 0
    for y in range(h):
        x = 0
        while x < w:
            if px[x, y] > 127:
                s0 = x
                while x < w and px[x, y] > 127:
                    x += 1
                rect(layer, du + s0 * PX, dv - (y + 1) * PX, du + x * PX, dv - y * PX, net); n += 1
            else:
                x += 1
    return n

gnd = b.GetNetcodeFromNetname("GND")
nc = runs(big, pcbnew.F_Cu, u0 - k * PX, vtop + k * PX, gnd)
n = runs(img, pcbnew.F_Mask, u0, vtop)
tie = (-4.9, 28.6)                      # ties the front pour on the tab to ground, so the letters are not floating
if not any(t.GetClass() == "PCB_VIA" and abs(uv(t.GetPosition())[0] - tie[0]) < 0.02 and abs(uv(t.GetPosition())[1] - tie[1]) < 0.02 for t in b.GetTracks()):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(100 + tie[0]), MM(137 - tie[1]))); v.SetWidth(pcbnew.F_Cu, MM(0.45)); v.SetDrill(MM(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNetCode(gnd); b.Add(v)
w, h = img.size
pcbnew.SaveBoard(path, b)
print("wordmark: cap %.2f, %.2f x %.2f mm, v %.2f..%.2f, %d mask openings, %d copper strips, %.2f mm from the nearest via centre, replaced %d old shapes" % (CAP, w * PX, h * PX, BASE, vtop, n, nc, near, len(old)))
