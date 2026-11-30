"""Quick placement check: courtyard overlaps + anything off-board, compact. usage: drcq.py A|B"""
import json, os, subprocess, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
name = "probe_sensor_A" if sys.argv[1] == "A" else "probe_power_B"
pcb = os.path.join(ROOT, name, name + ".kicad_pcb")
out = os.path.join(ROOT, name, "drc.json")
subprocess.run([r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe", "pcb", "drc", "--format", "json", "--severity-all", "-o", out, pcb], capture_output=True)
d = json.load(open(out))
cnt = collections.Counter(i["type"] for i in d["violations"])
print(dict(cnt), "unconnected", len(d.get("unconnected_items", [])))
import re
for i in d["violations"]:
    if i["type"] in ("unconnected_items", "silk_overlap", "lib_footprint_mismatch"):
        continue
    if len(sys.argv) > 2 and i["type"] not in sys.argv[2:]:
        continue
    refs = [re.sub(r"^.*?(of |Footprint )", "", x.get("description", ""))[:26] for x in i["items"]]
    print(" ", i["type"], "|", " | ".join(refs), "@%.1f,%.1f" % (i["items"][0]["pos"]["x"] - 100, 137 - i["items"][0]["pos"]["y"]))
