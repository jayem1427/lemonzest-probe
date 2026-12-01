#include "trigger.h"
#include "config.h"

static uint32_t isqrt64(uint64_t v) {
    uint64_t r = 0, bit = 1ULL << 62;
    while (bit > v) bit >>= 2;
    while (bit) {
        if (v >= r + bit) { v -= r + bit; r = (r >> 1) + bit; } else { r >>= 1; }
        bit >>= 2;
    }
    return (uint32_t)r;
}

void trig_zero(trig_t *t) {
    for (int i = 0; i < 3; i++) t->sum_a[i] = t->sum_b[i] = 0;
    t->zero_left = ZERO_SAMPLES;
}

unsigned trig_sample(trig_t *t, const int16_t a[3], const int16_t b[3]) {
    unsigned ev = 0;
    if (t->zero_left) {
        for (int i = 0; i < 3; i++) { t->sum_a[i] += a[i]; t->sum_b[i] += b[i]; }
        if (--t->zero_left == 0) {
            for (int i = 0; i < 3; i++) {
                t->base_a[i] = t->sum_a[i] * (1 << BASELINE_SHIFT) / ZERO_SAMPLES;
                t->base_b[i] = t->sum_b[i] * (1 << BASELINE_SHIFT) / ZERO_SAMPLES;
            }
            t->overtravel = false;
            t->on_count = t->off_count = 0;
            ev |= TRIG_EV_ZEROED;
            if (t->triggered) { t->triggered = false; ev |= TRIG_EV_RELEASE; }
        }
        return ev;
    }
    int32_t da[3], db[3];
    uint64_t sum = 0;
    for (int i = 0; i < 3; i++) {
        da[i] = a[i] - t->base_a[i] / (1 << BASELINE_SHIFT);
        db[i] = b[i] - t->base_b[i] / (1 << BASELINE_SHIFT);
        int64_t d = (int64_t)da[i] - db[i];   // a field common to both sensors cancels here
        sum += (uint64_t)(d * d);
    }
    t->metric = isqrt64(sum);

    if (!t->triggered) {
        t->on_count = (t->metric > THRESHOLD) ? (uint8_t)(t->on_count + 1) : 0;
        if (t->on_count >= ON_SAMPLES) {
            t->on_count = t->off_count = 0;
            t->triggered = true;
            ev |= TRIG_EV_HIT;
        } else if (t->metric < THRESHOLD / 4U) {
            // at rest: follow slow drift (temperature, creep) so the zero stays put
            for (int i = 0; i < 3; i++) { t->base_a[i] += da[i]; t->base_b[i] += db[i]; }
        }
    } else {
        t->off_count = (t->metric < THRESHOLD / 2U) ? (uint8_t)(t->off_count + 1) : 0;
        if (t->off_count >= OFF_SAMPLES) {
            t->off_count = 0;
            t->overtravel = false;
            t->triggered = false;
            ev |= TRIG_EV_RELEASE;
        }
    }
    if (t->triggered && !t->overtravel && t->metric > OVERTRAVEL) {
        t->overtravel = true;
        ev |= TRIG_EV_ALARM;
    }
    return ev;
}
