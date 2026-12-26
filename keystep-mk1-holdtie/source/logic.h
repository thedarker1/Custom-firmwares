/* SPDX-License-Identifier: GPL-3.0-or-later. No warranty. */
/* Hold-to-tie for KeyStep mk1 stock 1.0.28 step record. */
#include <stdint.h>
typedef struct { uint32_t magic, t0, len0; } htt_t;
#define MAGIC 0x48545431u
static uint32_t eff_len(const uint8_t *r, const uint8_t *s) {
    return (r[0x15] || (s[0x403] & 1)) ? 0 : s[0x400];   /* fresh take */
}
static int idle(const uint8_t *r) { return *(const uint16_t *)(r+0x10) == *(const uint16_t *)(r+0x12); }
static void htt_start(htt_t *st, uint32_t now, uint32_t len) { st->magic = MAGIC; st->t0 = now; st->len0 = len; }
/* called after a chord has been released and stock code has written it */
static void htt_finish(htt_t *st, uint8_t *s, uint32_t now, uint32_t ticks, uint32_t bpm100) {
    if (st->magic != MAGIC) return;
    st->magic = 0;
    uint32_t len = s[0x400];
    if (len != st->len0 + 1 || !bpm100) return;          /* Tap used, or full */
    uint32_t step = 125000u * ticks / bpm100;            /* in 100 us units */
    if (!step) return;
    uint32_t n = (now - st->t0 + step/2) / step;
    uint32_t first = len - 1;
    if (n > 64 - first) n = 64 - first;
    if (n < 2 || (s[first*16] & 0x80)) return;
    for (uint32_t i = 1; i < n; i++)
        for (int k = 0; k < 16; k++) s[(first+i)*16+k] = s[first*16+k];
    int next = s[0x404] == 1;                            /* Tie to Next */
    for (uint32_t i = 0; i < n-1; i++) s[(first+i+(next?0:1))*16+1] |= 0x80;
    s[0x400] = first + n;
}
