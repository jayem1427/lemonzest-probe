"""Board-only (no components) orthographic renders of the branded mock-up boards, cropped to the board outline,
for use as decals on the 3D model. Output: mockup/decal/<name>_<side>.png. Run with KiCad's Python."""
import os, subprocess
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
out = os.path.join(ROOT, "mockup", "decal")
os.makedirs(out, exist_ok=True)
for name in ("probe_sensor_A", "probe_power_B"):
    t = open(os.path.join(ROOT, "mockup", name, name + ".kicad_pcb"), encoding="utf-8").read()
    res, i = [], 0
    while True:
        j = t.find("(model ", i)
        if j < 0:
            res.append(t[i:])
            break
        res.append(t[i:j])
        depth, k = 0, j
        while True:
            if t[k] == "(":
                depth += 1
            elif t[k] == ")":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        i = k + 1
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".kicad_pcb")
    open(p, "w", encoding="utf-8").write("".join(res))
    for side in ("top", "bottom"):
        png = os.path.join(out, "%s_%s.png" % (name, side))
        subprocess.run([CLI, "pcb", "render", "--side", side, "--background", "transparent", "--quality", "high", "--width", "2400", "--height", "2400",
                        "--zoom", "0.9", "-o", png, p], capture_output=True)
        im = Image.open(png).convert("RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
        im = im.crop(bb)
        bg = Image.new("RGBA", im.size, (14, 12, 10, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(png)
        print(name, side, im.size, "aspect %.4f" % (im.size[0] / im.size[1]))
