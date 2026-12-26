/* SPDX-License-Identifier: GPL-3.0-or-later. No warranty. */
#include "logic.h"
#include "ui.h"
void orig_step_key(uint8_t *r, uint32_t msg);
void orig_press(uint8_t *b);
void orig_release(uint8_t *b);
void orig_blink_tick(void *leds);
void leds_set_bit(void *leds, int bit, int on);
uint32_t stock_ticks(const void *clk, uint32_t div);
#define ST    ((htt_t *)0x2000B000)
#define UI    ((ui_t *)0x2000B020)
#define TICK  (*(volatile uint32_t *)0x20000070)
#define SHIFT (*(volatile uint8_t *)0x2000005F)
#define CLOCK ((const uint8_t *)0x20001780)
#define LED_REC 5
/* RAM is random at power-up: clear our state the first time it is seen */
static void ui_boot(void) {
    static const uint32_t K = 0xB007C0DEu;
    uint32_t *seen = (uint32_t *)0x2000B040;
    if (*seen != K) { UI->on = UI->swallow = UI->left = UI->tap = 0; ST->magic = 0; *seen = K; }
}
void hook_step_key(uint8_t *r, uint32_t msg) {
    ui_boot();
    if (UI->on != ON_MAGIC) { orig_step_key(r, msg); return; }
    int was_idle = idle(r), tap = r[0x17] | r[0x1a];
    orig_step_key(r, msg);
    uint8_t *s = *(uint8_t **)(r+0x30);
    if (was_idle && !idle(r)) htt_start(ST, TICK, eff_len(r, s));
    else if (!was_idle && idle(r)) {
        if (tap || r[0x1a]) ST->magic = 0;
        else htt_finish(ST, s, TICK, stock_ticks(CLOCK, CLOCK[0x48]), *(const uint16_t *)(CLOCK+0x0E));
    }
}
void hook_press(uint8_t *b) {
    ui_boot();
    uint8_t *leds = *(uint8_t **)(b+4);
    if (ui_press(UI, b[0x0d], TICK, (uint32_t)leds, !((leds[0x26] >> LED_REC) & 1))) { ST->magic = 0; return; }
    orig_press(b);
}
void hook_release(uint8_t *b) {
    ui_boot();
    if (ui_release(UI, b[0x0d])) return;
    orig_release(b);
}
void hook_blink_tick(void *leds) {
    orig_blink_tick(leds);
    ui_boot();
    if ((uint32_t)leds != UI->leds) return;
    int v = ui_tick(UI, TICK);
    if (v >= 0) leds_set_bit(leds, LED_REC, !v);   /* LEDs are active low */
}
