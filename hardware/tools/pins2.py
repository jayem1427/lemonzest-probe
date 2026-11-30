import re, sys, os
BASE = r"C:\Program Files\KiCad\10.0\share\kicad\symbols"
def pins(ls):
    lib, sym = ls.split(":")
    p = os.path.join(BASE, lib + ".kicad_symdir", sym + ".kicad_sym") if lib != "ProbeLib" else None
    txt = open(p, encoding="utf-8").read() if p else open("../lib/ProbeLib.kicad_sym", encoding="utf-8").read()
    ext = re.search(r'\(extends "([^"]+)"', txt)
    if ext:
        txt = open(os.path.join(BASE, lib + ".kicad_symdir", ext.group(1) + ".kicad_sym"), encoding="utf-8").read()
    return re.findall(r'\(pin \w+ \w+\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(name "([^"]*)".*?\(number "([^"]*)"', txt, re.S)
if __name__ == "__main__":
    for ls in sys.argv[1:]:
        print(ls, " ".join("%s:%s@%s,%s/%s" % (n, nm[:6], x, y, a) for x, y, a, nm, n in pins(ls)))
