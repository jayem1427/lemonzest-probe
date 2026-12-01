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
KEEP = ("J1",)  # on board A the USB-C connector J1 is placed
LCSC = {"LIS2DW12TR": "C189624", "CSD17381F4": "C2869182", "MCP73831T-2ACI/MC": "C411870", "XB6042Q2SV": "C2759999",
        "TPS62840YBGR": "C2071139", "GT-USB-7010ASV": "C2988369", "2u2": "C12530",
        "100n": "C1525", "4u7": "C23733", "22u": "C59461", "RED": "C2286", "GREEN": "C12624", "IR940": "C93768",
        "10k": "C25744", "5k1": "C25905", "1M": "C26083", "100k": "C25741", "47k": "C25792", "100R": "C25076", "33R": "C23140",
        "ZERO": "C49234121", "IR940-SIDE": "C5879342", "0R": "C17168", "BLUE": "C2986058", "WHITE": "C2290", "1u": "C52923"}
DESC = {"100n": "100nF 16V X7R 0402", "4u7": "4.7uF 6.3V X5R 0402", "22u": "22uF 6.3V X5R 0603", "10u": "10uF 6.3V X5R 0402",
        "470n": "470nF 10V X5R 0402", "10n": "10nF 16V X7R 0402", "2u2": "2.2uF 6.3V X5R 0402",
        "10k": "10k 1% 0402", "5k1": "5.1k 1% 0402", "100k": "100k 1% 0402", "1M": "1M 1% 0402", "47k": "47k 1% 0402",
        "100R": "100R 1% 0402", "33R": "33R 1% 0603", "4k7": "4.7k 1% 0402", "10M": "10M 1% 0402", "4M7": "4.7M 1% 0402",
        "RED": "LED red 0603", "GREEN": "LED green 0603", "IR940": "IR LED 940nm 0603 (IR19-21C/TR8)", "ZERO": "B3U-1000P type tact switch",
        "MSPM0G3519SRHBR": "TI MSPM0G3519SRHBR VQFN-32 (not in JLCPCB stock - order from TI; MSPM0G3507SRHBR C20618748 is pin-compatible)",
        "MLX90394RLD-AAA-000": "Melexis MLX90394RLD-AAA-000-RE UTDFN-6 (not in JLCPCB stock - global sourcing / consign)",
        "LIS2DW12TR": "LIS2DW12TR LGA-12", "CSD17381F4": "TI CSD17381F4 FemtoFET 1.0x0.6", "MCP73831T-2ACI/MC": "MCP73831T-2ACI/MC DFN-8 2x3",
        "XB6042Q2SV": "XB6042Q2SV DFN1x1-4", "0R": "0R 1% 0402 jumper", "IR940-SIDE": "IR LED 940nm right-angle 3.0x1.0 (Kingbright APA3010F3C-GX)", "1u": "1uF 10V X5R 0402", "BLUE": "LED blue 0603", "WHITE": "LED white 0603",
        "BQ25155YFPR": "TI BQ25155YFPR DSBGA-20 0.4 mm pitch (not found in JLCPCB stock search - order from TI)",
        "TPS7A0218PDQNR": "TI TPS7A0218PDQNR X2SON-4 1x1 (not found in JLCPCB stock search - order from TI)", "TPS62840YBGR": "TPS62840YBGR WCSP-6", "GT-USB-7010ASV": "G-Switch GT-USB-7010ASV USB-C 16P"}

subprocess.run([CLI, "pcb", "export", "gerbers", "-o", G + os.sep, "-l",
                "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts", PCB], capture_output=True)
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
    keep = base in KEEP and ref.split("_", 1)[0].endswith("A")
    if not keep and (base.startswith(SKIP_PREFIX) or ref.startswith(SKIP_PREFIX)):
        continue
    val = fp.GetValue()
    if "DNP" in val:
        continue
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
