"""Print compact pin tables (number:name) for stock KiCad 10 symbols. usage: pins.py Lib:Sym ..."""
import re, sys, os
BASE = r"C:\Program Files\KiCad\10.0\share\kicad\symbols"
for ls in sys.argv[1:]:
    lib, sym = ls.split(":")
    txt = open(os.path.join(BASE, lib + ".kicad_symdir", sym + ".kicad_sym"), encoding="utf-8").read()
    ext = re.search(r'\(extends "([^"]+)"', txt)
    if ext:
        txt = open(os.path.join(BASE, lib + ".kicad_symdir", ext.group(1) + ".kicad_sym"), encoding="utf-8").read()
    fp = re.search(r'\(property "Footprint" "([^"]*)"', txt)
    pins = re.findall(r'\(pin (\w+) \w+.*?\(name "([^"]*)".*?\(number "([^"]*)"', txt, re.S)
    print(ls, "ext=%s" % (ext.group(1) if ext else None), "fp=%s" % (fp.group(1) if fp else None))
    print("  " + " ".join("%s:%s(%s)" % (n, nm, t[:3]) for t, nm, n in pins))
