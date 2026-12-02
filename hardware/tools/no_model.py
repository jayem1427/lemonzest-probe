"""Drop the 3D model of footprints that are left unpopulated (bare holes), so renders do not show a part. usage (KiCad python): no_model.py REF [REF ...]"""
import os, sys, pcbnew
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "probe_sensor_A", "probe_sensor_A.kicad_pcb")
b = pcbnew.LoadBoard(path)
for ref in sys.argv[1:]:
    fp = b.FindFootprintByReference(ref)
    n = len(fp.Models())
    fp.Models().clear()
    print(ref, "models removed:", n)
pcbnew.SaveBoard(path, b)
