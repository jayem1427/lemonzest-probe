"""Build one fabrication panel holding two probes (2x board A + 2x board B), 6-layer, 0.8 mm.
Run with KiCad's Python after `pip install kikit`. Output: ROOT/panel/probe_panel.kicad_pcb"""
import os, re, shutil, subprocess, sys
import pcbnew
from kikit.panelize import Panel, Origin
from kikit import panelize_ui_impl as ki
from kikit.units import mm as MM_


def mm(v):
    return int(v * MM_)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
OUT = os.path.join(ROOT, "panel")
TMP = os.path.join(OUT, "_src")
GAP, RAIL = mm(3), mm(5)

# tight zone rectangles so one board's pours cannot spill onto the neighbour or the frame
ZONE = {"probe_sensor_A": "(xy 88.25 89.49) (xy 111.75 89.49) (xy 111.75 109.78) (xy 88.25 109.78)",
        "probe_power_B": "(xy 88.25 89.49) (xy 111.75 89.49) (xy 111.75 107.28) (xy 88.25 107.28)"}


def prepare(name):
    d = os.path.join(TMP, name)
    os.makedirs(d, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro"):
        shutil.copy(os.path.join(ROOT, name, name + ext), d)
    p = os.path.join(d, name + ".kicad_pcb")
    t = open(p, encoding="utf-8").read()
    t, n = re.subn(r"\(xy 86 88\)\s*\(xy 114 88\)\s*\(xy 114 112\)\s*\(xy 86 112\)", ZONE[name], t)
    t = re.sub(r"\(thickness [0-9.]+\)", "(thickness 0.8)", t, count=1)
    if '"In1.Cu"' not in t:
        t = re.sub(r'(\(0 "F.Cu" signal\))', r'\g<1> (4 "In1.Cu" signal) (6 "In2.Cu" signal)', t, count=1)
    open(p, "w", encoding="utf-8").write(t)
    subprocess.run([CLI, "pcb", "drc", "--refill-zones", "--save-board", "--format", "json", "-o", os.path.join(d, "drc.json"), p], capture_output=True)
    print(name, "zone outlines tightened:", n)
    return p


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(TMP)
    a, b = prepare("probe_sensor_A"), prepare("probe_power_B")
    out = os.path.join(OUT, "probe_panel.kicad_pcb")
    panel = Panel(out)
    src = pcbnew.LoadBoard(a)
    panel.inheritDesignSettings(src)
    panel.inheritProperties(src)
    panel.inheritCopperLayers(src)
    x0, y0 = mm(20), mm(20)
    for row in range(2):   # two probes per panel: each row is one board A + one board B
        y = y0 + row * (mm(21.04) + GAP)
        tag = "P%d" % (row + 1)
        panel.appendBoard(a, pcbnew.VECTOR2I(x0, y), origin=Origin.TopLeft, tolerance=mm(1),
                          refRenamer=lambda n, orig, tag=tag: "%sA_%s" % (tag, orig), netRenamer=lambda n, orig, tag=tag: "%sA_%s" % (tag, orig))
        panel.appendBoard(b, pcbnew.VECTOR2I(x0 + mm(23.5) + GAP, y), origin=Origin.TopLeft, tolerance=mm(1),
                          refRenamer=lambda n, orig, tag=tag: "%sB_%s" % (tag, orig), netRenamer=lambda n, orig, tag=tag: "%sB_%s" % (tag, orig))
    preset = {"framing": {"type": "frame", "hspace": GAP, "vspace": GAP, "width": RAIL, "slotwidth": 0}}
    framing = ki.dummyFramingSubstrate(panel.substrates, preset)
    panel.buildPartitionLineFromBB(framing)
    panel.clearTabsAnnotations()
    panel.buildTabAnnotationsFixed(1, 1, mm(4), mm(4), mm(0), framing)
    cuts = panel.buildTabsFromAnnotations(mm(0))
    panel.makeFrame(RAIL, RAIL, GAP, GAP)
    panel.makeMouseBites(cuts, mm(0.5), mm(0.8), mm(-0.3), mm(0.5))
    panel.addMillFillets(mm(1))
    panel.addCornerTooling(4, mm(2.5), mm(2.5), mm(1.5))
    panel.addCornerFiducials(3, mm(7), mm(2.5), mm(1), mm(2))
    # KiKit cannot merge project rules from two boards; board A has the tighter rules, so use those
    panel.sourcePaths = set(p for p in panel.sourcePaths if "sensor_A" in str(p))
    panel.save(reconstructArcs=True)
    print("panel saved", out)
