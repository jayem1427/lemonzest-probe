"""Branded silkscreen MOCK-UP: copies both boards to ROOT/mockup, adds wordmark / tagline / revision / logo
artwork on the outer-face silkscreen and renders them. The production boards are not touched.
Run with KiCad's Python (needs Pillow, which ships with it)."""
import os, shutil, subprocess, uuid
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
OUT = os.path.join(ROOT, "mockup")
FONT = os.path.join(OUT, "assets", "OpenCherry-Regular.otf")
LOGO = os.path.join(OUT, "assets", "minimonster.jpg")
PX = 0.025            # mm per artwork pixel
REV = "REV 0.1"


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


def logo_bitmap(width_mm):
    im = Image.open(LOGO).convert("L")
    mask = im.point(lambda v: 255 if v < 235 else 0)   # everything that is not the white background
    mask = mask.crop(mask.getbbox())
    w = int(width_mm / PX)
    return mask.resize((w, int(mask.height * w / mask.width)), Image.LANCZOS)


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


ART = {
    "probe_sensor_A": [  # (kind, text/None, size_mm, u, v, rot90)
        ("text", "lemonzest", 1.8, 0.0, 28.05, False),
        ("logo", None, 4.6, 0.35, 33.9, False),
        ("text", REV, 0.8, 0.35, 30.6, False),
    ],
    "probe_power_B": [
        ("text", "WIRELESS", 0.8, -4.6, 31.6, False),
        ("text", "TOUCH PROBE", 0.8, -4.0, 30.45, False),
        ("text", REV, 0.8, 5.7, 33.2, True),
    ],
}

for name, items in ART.items():
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro"):
        shutil.copy(os.path.join(ROOT, name, name + ext), d)
    p = os.path.join(d, name + ".kicad_pcb")
    t = open(p, encoding="utf-8").read()
    add = []
    for kind, s, size, u, v, rot in items:
        img = text_bitmap(s, size) if kind == "text" else logo_bitmap(size)
        r, dims = rects(img, u, v, rot90=rot)
        add += r
        print(name, kind, s or "logo", "%.1f x %.1f mm" % dims, len(r), "rects")
    i = t.rindex(")")
    open(p, "w", encoding="utf-8").write(t[:i] + "\n".join(add) + "\n" + t[i:])
    for side, tag in (("top", "outer"), ("bottom", "inner")):
        subprocess.run([CLI, "pcb", "render", "--side", side, "--width", "1600", "--height", "1300", "--zoom", "0.95",
                        "--quality", "high", "-o", os.path.join(OUT, "%s_%s_branded.png" % (name, tag)), p], capture_output=True)
print("done")
