"""After routing: delete dangling stubs reported by DRC, add GND pours on both layers. usage: post.py A|B"""
import json, os, subprocess, sys, pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
name = "probe_sensor_A" if sys.argv[1] == "A" else "probe_power_B"
path = os.path.join(ROOT, name, name + ".kicad_pcb")
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
MM = pcbnew.FromMM


def drc():
    out = os.path.join(ROOT, name, "drc.json")
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "--severity-all", "-o", out, path], capture_output=True)
    return json.load(open(out))


mode = sys.argv[2]
if mode == "clean":
    bad = [i for i in drc()["violations"] if i["type"] in ("track_dangling", "via_dangling")]
    if not bad:
        print("clean: nothing dangling")
        sys.exit(0)
    board = pcbnew.LoadBoard(path)
    tracks = list(board.GetTracks())
    kill = []
    for i in bad:
        p = i["items"][0]["pos"]
        px, py = MM(p["x"]), MM(p["y"])
        best = None
        for t in tracks:
            pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
            for q in pts:
                d = abs(q.x - px) + abs(q.y - py)
                if d < MM(0.05) and (best is None or d < best[0]):
                    best = (d, t)
        if best and all(best[1] is not k for k in kill):
            kill.append(best[1])
    for t in kill:
        board.Remove(t)
    pcbnew.SaveBoard(path, board)
    print("clean: removed", len(kill), "of", len(bad))
    sys.exit(0)

board = pcbnew.LoadBoard(path)
if not [z for z in board.Zones() if z.GetLayer() == pcbnew.F_Cu]:
    gnd = board.GetNetcodeFromNetname("GND")
    assert gnd > 0, "GND net not found"
    plan = [(l, gnd) for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu)]
    for layer, net in plan:
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNetCode(net)
        o = z.Outline()
        o.NewOutline()
        for x, y in ((86, 88), (114, 88), (114, 112), (86, 112)):
            o.Append(MM(x), MM(y))
        z.SetLocalClearance(MM(0.15))
        z.SetMinThickness(MM(0.12))
        z.SetThermalReliefGap(MM(0.2))
        z.SetThermalReliefSpokeWidth(MM(0.25))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        board.Add(z)
    pcbnew.SaveBoard(path, board)
    print("zones added")
_t = open(path, encoding="utf-8").read()
_t2 = _t.replace("USB_C_Receptacle_G-Switch_GT-USB-7010ASV.step", "USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step")
if _t2 != _t:
    open(path, "w", encoding="utf-8").write(_t2)
subprocess.run([CLI, "pcb", "drc", "--refill-zones", "--save-board", "--format", "json", "-o",
                os.path.join(ROOT, name, "drc.json"), path], capture_output=True)
print("zones filled")
