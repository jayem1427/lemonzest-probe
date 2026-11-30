"""Export JLCPCB upload files for the panel: gerbers zip, BOM and placement (CPL) in JLCPCB's column format.
Run with KiCad's Python. Output: ROOT/panel/jlcpcb/"""
import csv, os, subprocess, zipfile, collections
import pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PCB = os.path.join(ROOT, "panel", "probe_panel.kicad_pcb")
OUT = os.path.join(ROOT, "panel", "jlcpcb")
G = os.path.join(OUT, "gerbers")
os.makedirs(G, exist_ok=True)

# parts that are NOT machine-placed: wire holes, pads, mechanical, panel features
SKIP_PREFIX = ("H", "TP", "J", "KiKit", "FID", "REF")
KEEP = ("A_J1",)  # the USB-C connector is placed
LCSC = {"MLX90393SLW-ABA-011": "C2649492", "STM32L412KBU6": "C529439", "MCP73831T-2ACI/OT": "C424093",
        "100n": "C1525", "1u": "C52923", "4u7": "C23733", "22u": "C59461", "RED": "C2286", "ORANGE": "C2286", "GREEN": "C12624",
        "IR940": "C93768", "USB-C": "C165948", "10k": "C25744", "5k1": "C25905", "1M": "C26083", "1k": "C11702",
        "100k": "C25741", "47k": "C25792", "100R": "C25076", "33R": "C23140", "ZERO": "C49234121", "LIS2DH12TR": "C110926",
        "DMN2075U": "C20917", "MMBT3904": "C20526", "DW01A": "C351410", "XC6206P332MR": "C5446"}
DESC = {"100n": "100nF 16V X7R 0402", "1u": "1uF 10V X5R 0402", "4u7": "4.7uF 6.3V X5R 0402", "22u": "22uF 6.3V X5R 0603",
        "10k": "10k 1% 0402", "5k1": "5.1k 1% 0402", "100k": "100k 1% 0402", "1M": "1M 1% 0402", "1k": "1k 1% 0402",
        "47k": "47k 1% 0402", "100R": "100R 1% 0402", "33R": "33R 1% 0603", "RED": "LED red 0603", "GREEN": "LED green 0603",
        "ORANGE": "LED red 0603 (charge indicator; same part as RED)", "IR940": "IR LED 940nm 0603 (e.g. IR19-21C/TR8)", "ZERO": "Omron B3U-1000P tact switch",
        "USB-C": "USB-C 16P receptacle HRO TYPE-C-31-M-12 (or GCT USB4105)", "LIS2DH12TR": "LIS2DH12TR LGA-12",
        "DW01A": "DW01A SOT-23-6", "XC6206P332MR": "XC6206P332MR SOT-23", "DMN2075U": "AO3400A SOT-23 (JLCPCB basic part, replaces DMN2075U)", "MMBT3904": "MMBT3904 SOT-23"}

subprocess.run([CLI, "pcb", "export", "gerbers", "-o", G + os.sep, "-l",
                "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts", PCB], capture_output=True)
subprocess.run([CLI, "pcb", "export", "drill", "-o", G + os.sep, PCB], capture_output=True)
with zipfile.ZipFile(os.path.join(OUT, "probe_panel_gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(G)):
        if not f.endswith(".gbrjob"):
            z.write(os.path.join(G, f), f)

board = pcbnew.LoadBoard(PCB)
bb = board.GetBoardEdgesBoundingBox()
groups = collections.OrderedDict()
cpl = []
for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
    ref = fp.GetReference()
    base = ref.split("_", 1)[1] if "_" in ref else ref
    if ref not in KEEP and (base.startswith(SKIP_PREFIX) or ref.startswith(SKIP_PREFIX)):
        continue
    val = fp.GetValue()
    pkg = str(fp.GetFPID().GetLibItemName())
    groups.setdefault((val, pkg), []).append(ref)
    # placement point = centre of the pads (KiCad origins of connectors are not at the body centre)
    xs, ys = [], []
    for p in fp.Pads():
        b = p.GetBoundingBox()
        xs += [b.GetLeft(), b.GetRight()]
        ys += [b.GetTop(), b.GetBottom()]
    cx, cy = (min(xs) + max(xs)) / 2e6, (min(ys) + max(ys)) / 2e6
    cpl.append([ref, "%.3fmm" % cx, "%.3fmm" % -cy, "Bottom" if fp.IsFlipped() else "Top", "%g" % (fp.GetOrientationDegrees() % 360)])

with open(os.path.join(OUT, "probe_panel_bom.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (val, pkg), refs in groups.items():
        w.writerow([DESC.get(val, val), ",".join(refs), pkg, LCSC.get(val, "")])
with open(os.path.join(OUT, "probe_panel_cpl.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(cpl)
top = sum(1 for r in cpl if r[3] == "Top")
print("panel size mm: %.1f x %.1f" % (bb.GetWidth() / 1e6, bb.GetHeight() / 1e6))
print("BOM lines:", len(groups), " placements:", len(cpl), "(top %d, bottom %d)" % (top, len(cpl) - top))
print("pads placed:", sum(len(list(board.FindFootprintByReference(r[0]).Pads())) for r in cpl))
