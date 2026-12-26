.syntax unified
.thumb
.macro tramp name, resume, a, b:vararg
.section .text.\name,"ax"
.global \name
.thumb_func
\name:
    \a
    \b
    b.w \resume
.endm
tramp orig_step_key,   r_step,    "push {r0, r1, r4, lr}", mov r4, r0
tramp orig_press,      r_press,   "push {r1, r2, r3, r4, r5, r6, r7, lr}", mov r4, r0
tramp orig_release,    r_release, "push {r3, r4, r5, lr}", mov r4, r0
tramp orig_blink_tick, r_blink,   "push {r4, r5, r6, lr}", mov r5, r0
