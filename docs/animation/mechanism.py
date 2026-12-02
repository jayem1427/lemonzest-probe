"""Draws the mechanism animation (docs/images/mechanism.gif) from a section of the probe model on the
plane X = 0 and the field model in sim/magnet.py. The section file is exported from Fusion and is not in the repo.
usage: python docs/animation/mechanism.py path/to/section_x0.json [--frame N out.png]"""
import json, os, sys, textwrap
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle, Circle, FancyBboxPatch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sim"))
import magnet

FPS, SECONDS = 12, 14
PIVOT_R, PIVOT_Z, TOP_R, LEVER = magnet.SEAT_R, 26.5, magnet.TOP_R, magnet.LEVER
SIDE_MM, UP_MM = 2.0, 0.8          # stylus travel shown (far more than the travel that triggers)
SPRING_TOP, SPRING_BOT = 50.5, 33.8
INK, MUTED, BG = "#1c2430", "#5d6875", "#f7f7f4"
RED, GREEN, TEAL, AMBER = "#d63a3a", "#27b36a", "#1f7a8c", "#f0a030"
STYLE = {  # key prefix -> (fill, group)
    "Body1": ("#7b8591", "fixed"), "Body48": ("#aab3bd", "fixed"), "Body50": ("#aab3bd", "fixed"),
    "Body196": ("#c9cfd6", "fixed"), "Body205": ("#e6dfcf", "fixed"),
    "Body187": (AMBER, "carrier"), "Body3": ("#d98a1c", "carrier"), "Body59": ("#9aa3ad", "carrier"),
    "Body6": ("#c2185b", "carrier"), "Body2": ("#4f86d6", "piston"), "Body83": (RED, "piston"),
    "Body125": ("#39424d", "spring"),
    "A/probe_sensor_A_PCB": ("#16181c", "fixed"), "A/QFN": ("#3a3f47", "fixed"), "A/DFN": (GREEN, "fixed"),
    "A/LED": ("#e9e2c0", "fixed"), "A/R_0603": ("#3a3f47", "fixed"),
}
STEPS = [
    (0.0, "1  At rest", "The spring presses the piston down on the stylus carrier and holds the carrier in its seat. "
          "The magnet rides in the piston, midway between two sensors on the board."),
    (2.2, "2  Touch", "The part meets the ball. The stylus tips the carrier about the far side of its seat, "
          "and the near side lifts the piston."),
    (5.6, "3  Trigger", "The magnet moves toward sensor A and away from sensor B. The firmware watches the change "
          "in A - B. A stray field reaches both sensors equally and cancels."),
    (8.2, "4  Release", "The spring pushes the carrier back into its seat. How exactly it returns to the same place "
          "sets how well the probe repeats."),
    (10.0, "5  From below", "A push along the axis lifts the whole carrier, so the magnet moves the full distance."),
]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def pose(t):
    """Returns (sideways tip travel, upward travel, wall face y, floor top z) at time t."""
    side = SIDE_MM * (ease((t - 3.4) / 2.2) - ease((t - 8.2) / 1.3))
    up = UP_MM * (ease((t - 10.8) / 1.2) - ease((t - 12.6) / 1.1))
    wall = 1.0 + 5.0 * (1 - ease((t - 2.2) / 1.2)) - side + 9.0 * ease((t - 8.2) / 1.3)
    floor = 3.0 - 4.0 * (1 - ease((t - 10.0) / 0.8)) + up - 4.0 * ease((t - 12.6) / 1.1)
    return side, up, wall, floor


def lift_of(side, up):
    return side / LEVER * (PIVOT_R + TOP_R) + up


def reading(lift):
    b = [magnet.field(z, lift)[1] / 1e3 for z in magnet.SENS_Z]
    return b[0], b[1], (magnet.metric(lift) if lift > 1e-6 else 0.0)


def patch(loops, fc, move):
    v, c = [], []
    for l in loops:
        if len(l["pts"]) < 3: continue
        p = move(np.array(l["pts"]))
        v += list(p) + [p[0]]; c += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    return PathPatch(Path(v, c), fc=fc, ec=INK, lw=0.5, joinstyle="round") if v else None


def label(ax, text, xy, at, ha):
    ax.annotate(text, xy=xy, xytext=at, ha=ha, va="center", fontsize=9.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7, shrinkA=2, shrinkB=0))
    ax.add_patch(Circle(xy, 0.22, fc=INK, ec="none", zorder=9))


def frame(section, t, hist):
    side, up, wall, floor = pose(t)
    lift = lift_of(side, up)
    phi = -side / LEVER
    piv = np.array([PIVOT_R, PIVOT_Z])
    rot = np.array([[np.cos(phi), -np.sin(phi)], [np.sin(phi), np.cos(phi)]])
    carrier = lambda p: (np.atleast_2d(p) - piv) @ rot.T + piv + [0, up]
    moves = {
        "fixed": lambda p: p,
        "carrier": carrier,
        "piston": lambda p: p + [0, lift],
        "spring": lambda p: np.column_stack(
            [p[:, 0], SPRING_TOP - (SPRING_TOP - p[:, 1]) * (1 - lift / (SPRING_TOP - SPRING_BOT))]),
    }
    fig = plt.figure(figsize=(11, 7.2), dpi=100, facecolor=BG)
    ax = fig.add_axes([0.0, 0.0, 0.56, 1.0]); ax.set_facecolor(BG)
    ax.set_xlim(-27.5, 25.5); ax.set_ylim(-0.5, 56.5); ax.set_aspect("equal"); ax.axis("off")
    for key, faces in section.items():
        st = next((v for k, v in STYLE.items() if key == k or (k.startswith("A/") and key.startswith(k))), None)
        if not st: continue
        for loops in faces:
            pp = patch(loops, st[0], moves[st[1]])
            if pp: ax.add_patch(pp)
    ax.add_patch(Rectangle((wall, 0.5), 9, 9, fc="#8fa3b8", ec=INK, lw=0.5, hatch="///"))
    ax.add_patch(Rectangle((-5, floor - 3.0), 10, 3.0, fc="#8fa3b8", ec=INK, lw=0.5, hatch="///"))
    mz = magnet.MAG_Z + lift
    ba, bb, counts = reading(lift)
    trig = counts > magnet.THRESHOLD
    if trig:
        for r in (2.0, 3.6, 5.2):
            th = np.linspace(np.pi * 0.72, np.pi * 1.28, 30)
            ax.plot(-8.9 + r * np.cos(th), 46.4 + r * np.sin(th), color=RED, lw=1.6, alpha=0.9 - r * 0.12)
        ax.text(-15.2, 46.4, "IR", color=RED, fontsize=10, weight="bold", ha="right", va="center")
    label(ax, "tool holder", (-12, 55.3), (-15.5, 55.3), "right")
    label(ax, "spring", (4.0, 44.5), (14.0, 47.0), "left")
    label(ax, "board A", (-7.75, 41.5), (-15.5, 41.5), "right")
    label(ax, "sensor A", (-7.1, 34.6), (-15.5, 36.6), "right")
    label(ax, "magnet", (-5.3, mz), (-15.5, 32.6), "right")
    label(ax, "sensor B", (-7.1, 29.0), (-15.5, 28.6), "right")
    label(ax, "piston", (1.0, 45.0 + lift), (14.0, 53.5), "left")
    label(ax, "battery shell", (9.0, 40.0), (14.0, 40.0), "left")
    label(ax, "stylus carrier", tuple(carrier([5.0, 28.6])[0]), (14.0, 30.5), "left")
    label(ax, "seat", (PIVOT_R + 0.3, 26.4), (14.0, 26.2), "left")
    label(ax, "bottom cap", (8.5, 24.2), (14.0, 22.0), "left")
    label(ax, "stylus", tuple(carrier([0.0, 14.0])[0]), (-15.5, 14.0), "right")
    ball = carrier([0.0, 4.0])[0]
    label(ax, "ruby ball", (ball[0] - 0.7, ball[1]), (-15.5, 5.0), "right")

    fig.text(0.585, 0.935, "LemonZest touch probe", fontsize=19, weight="bold", color=INK)
    fig.text(0.585, 0.895, "How a touch becomes a trigger", fontsize=12.5, color=MUTED)
    step = [s for s in STEPS if s[0] <= t][-1]
    for i, s in enumerate(STEPS):
        fig.patches.append(FancyBboxPatch((0.585 + i * 0.079, 0.835), 0.07, 0.022,
                                          boxstyle="round,pad=0.002,rounding_size=0.008", transform=fig.transFigure,
                                          fc=AMBER if s is step else "#dcdfe3", ec="none"))
    fig.text(0.585, 0.785, step[1], fontsize=14, weight="bold", color=INK)
    fig.text(0.585, 0.755, "\n".join(textwrap.wrap(step[2], 52)), fontsize=10.5, color=INK, va="top", linespacing=1.45)

    hist.append((t, ba, bb, counts))
    h = np.array(hist)
    a1 = fig.add_axes([0.63, 0.37, 0.33, 0.17]); a2 = fig.add_axes([0.63, 0.13, 0.33, 0.17])
    for a in (a1, a2):
        a.set_facecolor(BG); a.set_xlim(0, SECONDS); a.tick_params(labelsize=8, colors=MUTED, length=0)
        a.set_xticks([])
        for s in ("top", "right"): a.spines[s].set_visible(False)
        for s in ("left", "bottom"): a.spines[s].set_color("#b9bec5")
    a1.plot(h[:, 0], h[:, 1], color=GREEN, lw=2); a1.plot(h[:, 0], h[:, 2], color=TEAL, lw=2)
    lo, hi = FIELD_RANGE
    a1.set_ylim(lo - 0.08 * (hi - lo), hi + 0.25 * (hi - lo))
    a1.set_title("Field at each sensor, mT (computed)", fontsize=9.5, color=INK, loc="left")
    a1.text(SECONDS - 1.0, hi + 0.08 * (hi - lo), "A", color=GREEN, fontsize=10, weight="bold", ha="right")
    a1.text(SECONDS - 0.2, hi + 0.08 * (hi - lo), "B", color=TEAL, fontsize=10, weight="bold", ha="right")
    a2.plot(h[:, 0], np.maximum(h[:, 3], 1), color=RED, lw=2); a2.set_yscale("log"); a2.set_ylim(1, 60000)
    a2.axhline(magnet.THRESHOLD, color=INK, lw=0.8, ls="--")
    a2.text(0.15, magnet.THRESHOLD * 1.6, "trigger threshold", fontsize=8.5, color=INK)
    a2.set_title("Change in A - B, sensor counts (log scale)", fontsize=9.5, color=INK, loc="left")
    fig.patches.append(FancyBboxPatch((0.585, 0.575), 0.375, 0.05, boxstyle="round,pad=0.004,rounding_size=0.012",
                                      transform=fig.transFigure, fc=RED if trig else "#e4e6e9", ec="none"))
    fig.text(0.7725, 0.60, "TRIGGERED: wired output and IR code sent" if trig else "waiting for a touch",
             fontsize=11, weight="bold", color="white" if trig else MUTED, ha="center", va="center")
    fig.text(0.585, 0.03, "Section through probe mule v201 (mechanics by shopkeeper).\n"
             "Motion is exaggerated: by this model the real trigger comes after\n"
             "about 6 um of sideways tip travel. Computed, not measured.",
             fontsize=8, color=MUTED, linespacing=1.4)
    fig.canvas.draw()
    img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
    plt.close(fig)
    return img


ALL = [reading(lift_of(*pose(k / FPS)[:2])) for k in range(FPS * SECONDS)]
FIELD_RANGE = (min(min(r[0], r[1]) for r in ALL), max(max(r[0], r[1]) for r in ALL))

if __name__ == "__main__":
    section = json.load(open(sys.argv[1]))
    if "--frame" in sys.argv:
        i = sys.argv.index("--frame"); n = int(sys.argv[i + 1])
        hist = [(k / FPS,) + ALL[k] for k in range(n)]
        frame(section, n / FPS, hist).save(sys.argv[i + 2]); sys.exit()
    hist, frames = [], []
    for k in range(FPS * SECONDS):
        frames.append(frame(section, k / FPS, hist))
    pal = frames[FPS * 7].quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out = os.path.join(HERE, "..", "images", "mechanism.gif")
    q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / FPS), loop=0)
    print(os.path.abspath(out), os.path.getsize(out) // 1024, "kB", len(q), "frames")
