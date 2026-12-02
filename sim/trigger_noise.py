"""Sensor noise against speed: for each MLX90394 filter setting, the false-trigger rate at the firmware's
threshold, the lowest safe threshold, and the spread of the trigger point at a given feed.
Noise and conversion times are from the MLX90394 datasheet rev 004 (tables 12 and 13, CONFIG = 1, OSR_HALL = 1).
usage: python sim/trigger_noise.py [feed mm/min ...]"""
import math, sys
import magnet

NOISE_F0 = 6.5        # uT rms per axis at DIG_FILT = 0 (table 12); each filter step divides it by sqrt(2) (figures 5, 6)
BUS_MS = 1.0          # per sample for starting and reading both sensors over software I2C (assumption)
LEVER = (magnet.SEAT_R + magnet.TOP_R) / magnet.LEVER
SLOPE = magnet.metric(0.001) * magnet.UT_PER_COUNT   # uT of trigger number per um of magnet lift


def conv_us(f):
    """One axis, OSR = 1: fits the three datasheet points 220, 1820 and 13800 us at DIG_FILT 0, 4 and 7."""
    return 113 + 107 * 2 ** f


def tail(x):
    """Chance that the length of a 3-axis Gaussian vector (unit sigma per axis) exceeds x."""
    return math.erfc(x / math.sqrt(2)) + math.sqrt(2 / math.pi) * x * math.exp(-x * x / 2)


def row(f, feed):
    sigma = NOISE_F0 / math.sqrt(2) ** f * math.sqrt(2)          # per axis, of A - B
    period = (3 * conv_us(f) + 73) / 1000 + BUS_MS               # ms per sample
    thr_ut = magnet.THRESHOLD * magnet.UT_PER_COUNT
    per_hour = tail(thr_ut / sigma) * 3600e3 / period
    x = 3.0
    while tail(x) * 3600e3 / period * 1000 > 1: x += 0.01        # under one false trigger per 1000 hours
    safe = math.ceil(x * sigma / magnet.UT_PER_COUNT)
    step = feed / 60 * period                                    # um of tip travel between two samples
    spread = math.hypot(step / math.sqrt(12), sigma / SLOPE / LEVER)
    return sigma, period, per_hour, safe, safe * magnet.UT_PER_COUNT / SLOPE / LEVER, step, spread


if __name__ == "__main__":
    feeds = [float(a) for a in sys.argv[1:]] or [50.0, 100.0]
    print("chip default after reset: DIG_FILT 4 for X and Y, 5 for Z, OSR 1 (CTRL3 = 0xE1, CTRL4 = 0x95)")
    for feed in feeds:
        print("\nfeed %.0f mm/min, sideways touch, threshold %d counts" % (feed, magnet.THRESHOLD))
        print("filter | noise of A-B | sample | false triggers | lowest safe | its pre-travel | travel per | 1-sigma spread")
        print("       | uT per axis  |   ms   | per hour at 60 | threshold   | um at the tip  | sample, um | of trigger, um")
        for f in range(8):
            s, p, fh, safe, pre, step, spread = row(f, feed)
            print("   %d   |    %5.2f     | %5.1f  | %14.3g | %4d counts | %8.1f       | %7.1f    | %6.2f" % (f, s, p, fh, safe, pre, step, spread))
