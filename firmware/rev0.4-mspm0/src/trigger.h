// Trigger decision from the two magnetometer readings. No hardware access: tools/test_trigger.py runs it.
#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { TRIG_EV_HIT = 1, TRIG_EV_RELEASE = 2, TRIG_EV_ALARM = 4, TRIG_EV_ZEROED = 8 };

typedef struct {
    int32_t base_a[3], base_b[3];   // baselines, scaled by 2^BASELINE_SHIFT
    int32_t sum_a[3], sum_b[3];
    uint32_t metric;                // size of the differential change, raw counts
    uint16_t zero_left;
    uint8_t on_count, off_count;
    bool triggered, overtravel;
} trig_t;

void trig_zero(trig_t *t);                                             // start averaging a new zero
unsigned trig_sample(trig_t *t, const int16_t a[3], const int16_t b[3]); // returns TRIG_EV_* flags
