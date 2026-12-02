"""Supply voltage during the firmware's real IR pattern (the alarm code: 4 bursts of 23 carrier cycles).
One capacitor (PMID) fed from the cell through the cell's own resistance plus the charger's switch,
loaded by the IR LEDs through their 33 ohm resistors. Assumptions are listed in docs/simulation.md.
usage: python sim/ir_supply.py [--plot docs/images/sim_ir_supply.png]"""
import sys

VF, R_LED = 1.35, 33.0           # hardware/tools/checks.py
ON_US, OFF_US, CYCLES, GAP_US, BURSTS = 8, 17, 23, 600, 4   # firmware config.h
R_SWITCH = 0.135                 # ohm, BQ25155 cell-to-PMID switch, datasheet maximum (typical 0.1)
C_A, C_B = 48.4e-6, 22e-6        # fitted on PMID: board A, and board B's extra capacitor
DT = 0.25e-6


def run(v_cell, r_cell, leds, c_nom, keep=1.0, trace=False):
    """Returns (lowest PMID, lowest voltage at the cell terminals, peak LED current) and optionally the trace."""
    c, r = c_nom * keep, r_cell + R_SWITCH
    v = v_cell; t = 0.0; lo = v; lo_bat = v_cell; pk = 0.0; out = []
    burst_us = CYCLES * (ON_US + OFF_US)
    total = BURSTS * (burst_us + GAP_US)
    while t < total * 1e-6:
        us = (t * 1e6) % (burst_us + GAP_US)
        on = us < burst_us and (us % (ON_US + OFF_US)) < ON_US
        i_led = leds * max(v - VF, 0) / R_LED if on else 0.0
        i_cell = (v_cell - v) / r
        v += (i_cell - i_led) / c * DT; t += DT
        lo = min(lo, v); lo_bat = min(lo_bat, v_cell - i_cell * r_cell); pk = max(pk, i_led)
        if trace and int(t / DT) % 8 == 0: out.append((t * 1e3, v))
    return (lo, lo_bat, pk, out) if trace else (lo, lo_bat, pk)


if __name__ == "__main__":
    print("cell V | cell ohm | LEDs | cap kept | lowest PMID | lowest at cell | peak LED current")
    for leds, c in ((4, C_A), (6, C_A + C_B)):
        for v_cell in (3.4, 3.7):
            for r_cell in (0.5, 1.5, 3.0):
                for keep in (1.0, 0.4):
                    lo, lob, pk = run(v_cell, r_cell, leds, c, keep)
                    print("  %.1f  |   %.1f    |  %d   |  %3d %%   |   %.2f V    |    %.2f V      |  %.0f mA" % (v_cell, r_cell, leds, keep * 100, lo, lob, pk * 1e3))
    if "--plot" in sys.argv:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(9, 3.8))
        for r_cell in (0.5, 1.5, 3.0):
            tr = run(3.7, r_cell, 4, C_A, 0.4, trace=True)[3]
            ax.plot([p[0] for p in tr], [p[1] for p in tr], lw=0.8, label="cell resistance %.1f ohm" % r_cell)
        ax.axhline(3.0, color="C3", ls="--"); ax.text(0.02, 3.02, "3.0 V: the BQ25155 disconnects the cell below this (default setting)", color="C3", fontsize=8)
        ax.set(xlabel="time, ms", ylabel="PMID, V", title="Alarm code (4 bursts), board A alone, 3.7 V cell, capacitors at 40 % of nominal")
        ax.legend(loc="lower right"); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(sys.argv[sys.argv.index("--plot") + 1], dpi=110)
