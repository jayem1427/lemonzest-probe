"""Branded silkscreen MOCK-UP: copies both boards to ROOT/mockup, adds wordmark / tagline / revision / logo
artwork on the outer-face silkscreen and renders them. The production boards are not touched.
Run with KiCad's Python (needs Pillow, which ships with it)."""
import os, shutil, subprocess, uuid
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
OUT = os.path.join(ROOT, "mockup")
FONT = os.path.join(OUT, "assets", "OpenCherry-Regular.otf")
PX = 0.025            # mm per artwork pixel
REV = "REV 0.4.1"


def text_bitmap(s, cap_mm, tracking=-0.06):
    """Render text with tightened letter spacing. cap_mm = height of a capital letter."""
    size = 400
    font = ImageFont.truetype(FONT, size)
    cap = font.getbbox("H")
    scale = (cap_mm / PX) / (cap[3] - cap[1])
    font = ImageFont.truetype(FONT, max(8, int(size * scale)))
    em = font.size
    widths = [font.getlength(c) for c in s]
    total = int(sum(w + tracking * em for w in widths) + em)
    img = Image.new("L", (total, int(em * 1.6)), 0)
    d = ImageDraw.Draw(img)
    x = em * 0.3
    for c, w in zip(s, widths):
        d.text((x, em * 0.2), c, font=font, fill=255)
        x += w + tracking * em
    return img.crop(img.getbbox())


def rects(img, cx_u, cy_v, layer="F.SilkS", rot90=False):
    """Bitmap -> filled silkscreen rectangles (one per horizontal run), centred at board coords (u, v) in mm."""
    if rot90:
        img = img.rotate(90, expand=True)
    w, h = img.size
    px = img.load()
    x0 = 100 + cx_u - w * PX / 2
    y0 = 137 - cy_v - h * PX / 2
    out = []
    for y in range(h):
        x = 0
        while x < w:
            if px[x, y] > 127:
                s = x
                while x < w and px[x, y] > 127:
                    x += 1
                out.append('\t(gr_rect (start %.3f %.3f) (end %.3f %.3f) (stroke (width 0) (type default)) (fill yes) (layer "%s") (uuid "%s"))'
                           % (x0 + s * PX, y0 + y * PX, x0 + x * PX, y0 + (y + 1) * PX, layer, uuid.uuid4()))
            else:
                x += 1
    return out, (w * PX, h * PX)


GOLD = ("F.Cu", "F.Mask")      # exposed, ENIG-plated copper
SILK = ("F.SilkS",)
ART = {
    "probe_sensor_A": [  # (kind, text, cap height mm, u, v, rot90, layers)
        ("text", "lemonzest", 1.8, 0.0, 28.05, False, GOLD),
        ("text", "SENSOR", 0.7, 0.25, 34.6, False, SILK),
        ("text", REV, 0.7, 0.25, 33.4, False, SILK),
    ],
    "probe_power_B": [
        ("text", "WIRELESS", 0.8, -4.6, 31.6, False, SILK),
        ("text", "TOUCH PROBE", 0.8, -4.0, 30.45, False, SILK),
        ("text", REV, 0.8, 6.4, 33.0, True, SILK),
    ],
}
SIX = [("F.Cu", 0.035), ("prepreg", 0.1), ("In1.Cu", 0.0175), ("core", 0.15), ("In2.Cu", 0.0175), ("prepreg", 0.13), ("In3.Cu", 0.0175), ("core", 0.15), ("In4.Cu", 0.0175), ("prepreg", 0.1), ("B.Cu", 0.035)]
STACK = {"probe_sensor_A": SIX, "probe_power_B": SIX}


def stackup(name):
    """Black solder mask, white legend, ENIG finish."""
    o = ['(stackup', '(layer "F.SilkS" (type "Top Silk Screen") (color "White"))', '(layer "F.Paste" (type "Top Solder Paste"))',
         '(layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01))']
    n = 0
    for lay, th in STACK[name]:
        if lay.endswith(".Cu"):
            o.append('(layer "%s" (type "copper") (thickness %s))' % (lay, th))
        else:
            n += 1
            o.append('(layer "dielectric %d" (type "%s") (thickness %s) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))' % (n, lay, th))
    o += ['(layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01))', '(layer "B.Paste" (type "Bottom Solder Paste"))',
          '(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))', '(copper_finish "ENIG")', '(dielectric_constraints no)', ')']
    return (chr(10) + chr(9) + chr(9)).join(o)


for name, items in ART.items():
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro"):
        shutil.copy(os.path.join(ROOT, name, name + ext), d)
    p = os.path.join(d, name + ".kicad_pcb")
    t = open(p, encoding="utf-8").read()
    add = []
    for kind, txt, size, u, v, rot, layers in items:
        img = text_bitmap(txt, size)
        for layer in layers:
            r, dims = rects(img, u, v, layer=layer, rot90=rot)
            add += r
        print(name, txt, "%.1f x %.1f mm" % dims, "/".join(layers))
    k = t.index("(setup")
    t = t[:k + 6] + chr(10) + chr(9) + chr(9) + stackup(name) + t[k + 6:]
    i = t.rindex(")")
    open(p, "w", encoding="utf-8").write(t[:i] + "\n".join(add) + "\n" + t[i:])
    for side, tag in (("top", "outer"), ("bottom", "inner")):
        subprocess.run([CLI, "pcb", "render", "--side", side, "--width", "1600", "--height", "1300", "--zoom", "0.95",
                        "--quality", "high", "-o", os.path.join(OUT, "%s_%s_branded.png" % (name, tag)), p], capture_output=True)
    r = subprocess.run([CLI, "pcb", "export", "step", "--subst-models", "--user-origin", "100x137mm", "--force", "--include-tracks",
                        "--include-pads", "--include-silkscreen", "--include-soldermask", "-o", os.path.join(OUT, name + "_detailed.step"), p],
                       capture_output=True, text=True)
    print((r.stdout + r.stderr).strip().splitlines()[-1][:120])
print("done")
