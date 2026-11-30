"""Report where an s-expression file first closes its top-level form. usage: balance.py file"""
import sys
t = open(sys.argv[1], encoding="utf-8").read()
d, ins, esc = 0, False, False
for i, ch in enumerate(t):
    if ins:
        if esc:
            esc = False
        elif ch == chr(92):
            esc = True
        elif ch == '"':
            ins = False
    elif ch == '"':
        ins = True
    elif ch == "(":
        d += 1
    elif ch == ")":
        d -= 1
        if d == 0:
            print("depth 0 at", i, "of", len(t))
            print(repr(t[max(0, i - 300):i + 150]))
            break
