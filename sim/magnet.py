"""Field of the piston magnet at the two magnetometers, and the stylus travel needed to trigger.
The magnet (3 x 1.5 mm disc, axis toward board A) is summed as a grid of small dipoles.
Geometry is read off `probe mule v201`; the assumptions are listed in docs/simulation.md.
usage: python sim/magnet.py [--plot docs/images/sim_magnet.png]"""
import sys
import numpy as np

BR = 1.19            # T, N35 remanence (typical; grade tolerance is about +/-3 %)
DIA, THICK = 3.0, 1.5  # mm
MAG_Y = -5.15        # mm, magnet centre (faces at -5.9 and -4.4)
MAG_Z = 31.8
SENS_Y = -7.1        # mm, sensing element taken at mid-height of the package (assumption)
SENS_Z = (34.6, 29.0)  # A (upper), B (lower)
UT_PER_COUNT = 1.5   # firmware config.h, high range
THRESHOLD, OVERTRAVEL = 60, 6000  # counts, firmware config.h
SEAT_R, TOP_R, LEVER = 4.2, 5.5, 22.5  # mm: seat contact radius, piston contact radius, seat to ball centre
MU0 = 4e-7 * np.pi


def dipoles(n=14):
    """Positions (mm) and moment (A m2, along -y toward the board) of the cells that fill the disc."""
    xs = np.linspace(-DIA / 2, DIA / 2, n + 1); xs = (xs[:-1] + xs[1:]) / 2
    ys = np.linspace(-THICK / 2, THICK / 2, n // 2 + 1); ys = (ys[:-1] + ys[1:]) / 2
    x, y, z = np.meshgrid(xs, ys, xs, indexing="ij")
    keep = x ** 2 + z ** 2 <= (DIA / 2) ** 2
    pos = np.stack([x[keep], y[keep], z[keep]], 1)
    vol = np.pi * (DIA / 2) ** 2 * THICK * 1e-9
    return pos, BR / MU0 * vol / len(pos)


POS, M = dipoles()


def field(sensor_z, lift=0.0, side=0.0):
    """B (x, y, z) in uT at one sensor with the magnet lifted `lift` mm and shifted `side` mm in x."""
    r = (np.array([0.0, SENS_Y, sensor_z]) - (POS + [side, MAG_Y, MAG_Z + lift])) * 1e-3
    d = np.linalg.norm(r, axis=1)[:, None]
    m = np.array([0.0, -M, 0.0])
    b = MU0 / (4 * np.pi) * (3 * r * (r @ m)[:, None] / d ** 5 - m / d ** 3)
    return b.sum(0) * 1e6


def metric(lift, side=0.0, stray=(0.0, 0.0, 0.0)):
    """The firmware's trigger number in counts: |change of (A - B)| from rest. A uniform stray field cancels."""
    d = [(field(z, lift, side) + stray) - (field(z) + 0) for z in SENS_Z]
    return np.linalg.norm(d[0] - d[1]) / UT_PER_COUNT


def lift_at(counts):
    lo, hi = 0.0, 2.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if metric(mid) < counts else (lo, mid)
    return hi


if __name__ == "__main__":
    a, b = field(SENS_Z[0]), field(SENS_Z[1])
    print("at rest   A: By %.0f  Bz %.0f uT   B: By %.0f  Bz %.0f uT   (range +/-49100 uT typical, +/-43600 minimum)" % (a[1], a[2], b[1], b[2]))
    slope = metric(0.001) / 1.0
    print("sensitivity near rest: %.1f counts (%.0f uT) per um of magnet lift" % (slope, slope * UT_PER_COUNT))
    ratio = (SEAT_R + TOP_R) / LEVER
    lt, lo = lift_at(THRESHOLD), lift_at(OVERTRAVEL)
    print("lever: %.2f um of magnet lift per um of sideways tip travel (1.00 for a push from below)" % ratio)
    print("trigger   (%d counts): lift %.2f um -> tip %.1f um sideways, %.2f um from below" % (THRESHOLD, lt * 1e3, lt * 1e3 / ratio, lt * 1e3))
    print("overtravel (%d counts): lift %.0f um -> tip %.2f mm sideways, %.2f mm from below" % (OVERTRAVEL, lo * 1e3, lo / ratio, lo))
    print("stray uniform 500 uT on both sensors changes the metric by %.3f counts" % (metric(0.0, stray=(300, 300, 300))))
    print("magnet 0.05 mm sideways with no lift reads %.0f counts" % metric(0.0, side=0.05))
    for name, (dy, dbr) in {"gap +0.2 mm": (0.2, 0), "gap -0.2 mm": (-0.2, 0), "magnet 5 % weak": (0, -0.05)}.items():
        SENS_Y -= dy; k = 1 + dbr
        print("%-16s trigger lift %.2f um" % (name, lift_at(THRESHOLD / k) * 1e3)); SENS_Y += dy
    if "--plot" in sys.argv:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        h = np.linspace(0, 1.5, 151)
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
        ax[0].plot(h, [field(SENS_Z[0], x)[1] / 1e3 for x in h], label="sensor A (upper)")
        ax[0].plot(h, [field(SENS_Z[1], x)[1] / 1e3 for x in h], label="sensor B (lower)")
        ax[0].set(xlabel="magnet lift, mm", ylabel="field toward the board, mT", title="Each sensor"); ax[0].legend(); ax[0].grid(alpha=.3)
        ax[1].semilogy(h[1:], [metric(x) for x in h[1:]])
        ax[1].axhline(THRESHOLD, color="C3", ls="--"); ax[1].text(0.9, THRESHOLD * 1.3, "trigger threshold", color="C3")
        ax[1].axhline(OVERTRAVEL, color="C1", ls="--"); ax[1].text(0.05, OVERTRAVEL * 1.3, "over-travel alarm", color="C1")
        ax[1].set(xlabel="magnet lift, mm", ylabel="trigger number, counts", title="Change of A - B (what the firmware tests)"); ax[1].grid(alpha=.3, which="both")
        fig.tight_layout(); fig.savefig(sys.argv[sys.argv.index("--plot") + 1], dpi=110)
