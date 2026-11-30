"""Run kicad-cli DRC and print a compact summary. usage: drc.py A|B [maxlines]"""
import json, os, subprocess, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
name = "probe_sensor_A" if sys.argv[1] == "A" else "probe_power_B"
pcb = os.path.join(ROOT, name, name + ".kicad_pcb")
out = os.path.join(ROOT, name, "drc.json")
subprocess.run([r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe", "pcb", "drc", "--format", "json", "--severity-all",
                "--schematic-parity", "-o", out, pcb], capture_output=True)
d = json.load(open(out))
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 40
for key in ("violations", "unconnected_items", "schematic_parity"):
    items = d.get(key, [])
    cnt = collections.Counter(i["type"] for i in items)
    print(key, len(items), dict(cnt))
    n = 0
    for i in items:
        desc = " | ".join(x.get("description", "")[:60] for x in i.get("items", []))
        if "MountingHole" in desc and i["type"] in ("courtyards_overlap",):
            continue
        if n < lim:
            print("  %s: %s" % (i["type"], desc))
        n += 1
