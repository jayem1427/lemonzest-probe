"""Autoroute one board with Freerouting 1.9 on an inset boundary. usage: route.py A|B [passes]"""
import json, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
which = sys.argv[1]
passes = sys.argv[2] if len(sys.argv) > 2 else "40"
name = "probe_sensor_A" if which == "A" else "probe_power_B"
d = os.path.join(ROOT, name)
pcb = (d + "/" + name + ".kicad_pcb").replace("\\", "/")
dsn, ses = d + "/route.dsn", d + "/route.ses"
INSET = 0.28

src = open(os.path.join(os.path.dirname(__file__), "layout.py")).read()
ns = {}
exec(src[src.index("OUT_A = "):src.index("F, Bk =")], ns)
out = ns["OUT_A"] if which == "A" else ns["OUT_B"]
cx = sum(e[1][0] for e in out) / len(out)
cy = sum(e[1][1] for e in out) / len(out)
pts = []
for idx, e in enumerate(out):
    if e[0] != "A":
        continue
    c, a, b = e[1], e[2], e[3]
    nxt = out[(idx + 1) % len(out)][1]
    if math.hypot(b[0] - nxt[0], b[1] - nxt[1]) > math.hypot(a[0] - nxt[0], a[1] - nxt[1]):
        a, b = b, a
    r = math.hypot(a[0] - c[0], a[1] - c[1])
    mid = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1])
    # convex corner: arc bulges away from the board centre; concave fillet bulges toward it
    convex = (mid[0] * (c[0] - cx) + mid[1] * (c[1] - cy)) > 0 or r > 2
    if which == "A" and r < 1.5:
        convex = abs(c[0]) < 5  # the two r1 arcs at the tab tip are convex, the two at its root are concave
    rr = r - INSET if convex else r + INSET
    a0, a1 = math.atan2(a[1] - c[1], a[0] - c[0]), math.atan2(b[1] - c[1], b[0] - c[0])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    for k in range(7):
        t = a0 + da * k / 6
        pts.append((c[0] + rr * math.cos(t), c[1] + rr * math.sin(t)))
path = "  ".join("%d %d" % (round((100 + u) * 1000), round(-(137 - v) * 1000)) for u, v in pts + [pts[0]])

calls = os.path.join(d, "_calls.json")
json.dump([{"name": "open_board", "arguments": {"boardPath": pcb}}, {"name": "export_dsn", "arguments": {"boardPath": pcb, "outputPath": dsn}}], open(calls, "w"))
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "kc.py"), "call", calls, "10"], capture_output=True)
t = open(dsn).read()
for _l in ("In1.Cu", "In4.Cu"):
    t = re.sub(r"(\(layer %s\s+\(type )signal" % re.escape(_l), r"\g<1>power", t)
i = t.index("(boundary")
j = t.index("(path pcb 0", i)
k = t.index(")", j)
t = t[:j] + "(path pcb 0  " + path + t[k:]
open(dsn, "w").write(t)
TRY_S = int(os.environ.get("ROUTE_TIMEOUT", "120"))
for attempt in range(4):
    if os.path.exists(ses):
        os.remove(ses)
    log = open(os.path.join(d, "fr.log"), "w")
    fr = subprocess.Popen(["java", "-jar", os.path.expanduser("~/.kicad-mcp/freerouting-1.9.0.jar"), "-de", dsn, "-do", ses, "-mp", passes, "-mt", "1",
                           "-dct", "0", "-oit", "1"], stdout=log, stderr=subprocess.STDOUT)
    try:
        fr.wait(timeout=TRY_S)
    except subprocess.TimeoutExpired:
        # A failed router stays open behind an error window: end it and its children so no window is left on screen.
        subprocess.run(["taskkill", "/PID", str(fr.pid), "/T", "/F"], capture_output=True)
        print("router attempt %d hung past %d s, retrying" % (attempt + 1, TRY_S))
    log.close()
    if os.path.exists(ses):
        break
if not os.path.exists(ses):
    print("no SES produced")
    sys.exit(1)
json.dump([{"name": "open_board", "arguments": {"boardPath": pcb}}, {"name": "import_ses", "arguments": {"boardPath": pcb, "sesPath": ses}},
           {"name": "save_board", "arguments": {"force": True}}], open(calls, "w"))
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "kc.py"), "call", calls, "200"], capture_output=True, text=True)
print(re.findall(r'"tracks": \d+,\s+"vias": \d+', r.stdout))
