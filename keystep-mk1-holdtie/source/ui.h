/* SPDX-License-Identifier: GPL-3.0-or-later. No warranty. */
/* Hold Tap, press Stop (Rec off) toggles hold-to-tie. 2 flashes = on, 1 flash = off. */
#include <stdint.h>
#define ON_MAGIC 0x4C495645u
typedef struct { uint32_t on, swallow, edges, left, t0, orig, leds, tap; } ui_t;
#define FLASH_HALF 1500u            /* 150 ms in 100 us ticks */
static int ui_press(ui_t *u, int id, uint32_t now, uint32_t leds, uint8_t cur) {
    if (id == 4) { u->tap = ON_MAGIC; return 0; }       /* Tap stays factory */
    if (id != 6 || u->tap != ON_MAGIC) return 0;
    if (u->left && u->leds == leds) cur = u->orig;      /* mid-flash: true state */
    if (cur) return 0;                                  /* Rec lit: factory Stop */
    u->on = (u->on == ON_MAGIC) ? 0 : ON_MAGIC;
    u->swallow = ON_MAGIC;
    u->orig = cur;
    u->leds = leds; u->t0 = now; u->edges = (u->on == ON_MAGIC) ? 4 : 2;
    u->left = u->edges + 1;
    return 1;
}
static int ui_release(ui_t *u, int id) {
    if (id == 4) u->tap = 0;
    if (id != 6 || u->swallow != ON_MAGIC) return 0;
    u->swallow = 0; return 1;
}
/* returns -1 nothing to do, else the LED state to set */
static int ui_tick(ui_t *u, uint32_t now) {
    if (!u->left || u->left > 5) return -1;
    uint32_t done = u->edges + 1 - u->left;            /* phases already applied */
    if (now - u->t0 < done * FLASH_HALF) return -1;
    u->left--;
    if (!u->left) return u->orig;
    return (!(done & 1)) ^ (int)u->orig;
}
