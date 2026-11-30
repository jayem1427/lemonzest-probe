"""Render one board face to PNG for a quick look. usage: view.py A|B F|B [dpi]"""
import os, subprocess, sys, pymupdf
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
name = "probe_sensor_A" if sys.argv[1] == "A" else "probe_power_B"
side = sys.argv[2]
pcb = os.path.join(ROOT, name, name + ".kicad_pcb")
pdf = os.path.join(ROOT, name, "_view_%s.pdf" % side)
layers = "%s.Cu,%s.Fab,%s.CrtYd,Edge.Cuts" % (side, side, side) if len(sys.argv) < 5 else sys.argv[4]
cmd = [r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe", "pcb", "export", "pdf", "--mode-single", "-l", layers, "-o", pdf, pcb]
if side == "B":
    cmd.insert(5, "--mirror")
subprocess.run(cmd, capture_output=True)
d = pymupdf.open(pdf)
pg = d[0]
dr = pg.get_drawings()
r = pymupdf.Rect()
for x in dr:
    r |= x["rect"]
r = pymupdf.Rect(r.x0 - 4, r.y0 - 4, r.x1 + 4, r.y1 + 4)
out = pdf.replace(".pdf", ".png")
pg.get_pixmap(dpi=int(sys.argv[3]) if len(sys.argv) > 3 else 700, clip=r).save(out)
print(out)
