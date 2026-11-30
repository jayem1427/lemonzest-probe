"""Print pad bbox + courtyard bbox (relative to origin, rot 0) for each footprint type on a board."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
seen = set()
for fp in b.GetFootprints():
    name = str(fp.GetFPID().GetLibItemName())
    if name in seen:
        continue
    seen.add(name)
    o = fp.GetPosition()
    xs, ys = [], []
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        xs += [bb.GetLeft() - o.x, bb.GetRight() - o.x]
        ys += [bb.GetTop() - o.y, bb.GetBottom() - o.y]
    mm = lambda v: round(v / 1e6, 2)
    fp.BuildCourtyardCaches()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    extra = ""
    if "USB" in name or "SW_" in name or "PinHeader" in name or "SolderWire" in name:
        extra = " pads: " + " ".join("%s(%.2f,%.2f)" % (p.GetNumber(), (p.GetPosition().x - o.x) / 1e6, (p.GetPosition().y - o.y) / 1e6) for p in fp.Pads())
    print("%s %s rot=%s pads x[%s,%s] y[%s,%s] crtyd x[%s,%s] y[%s,%s]%s" % (
        fp.GetReference(), name, fp.GetOrientationDegrees(), mm(min(xs)), mm(max(xs)), mm(min(ys)), mm(max(ys)),
        mm(cy.GetLeft() - o.x), mm(cy.GetRight() - o.x), mm(cy.GetTop() - o.y), mm(cy.GetBottom() - o.y), extra))
