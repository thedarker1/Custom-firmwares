stock_ticks = 0x0800e821; leds_set_bit = 0x08013ae9;
r_step = 0x080151c5; r_press = 0x0800f3a5; r_release = 0x0800f7f5; r_blink = 0x08013b59;
SECTIONS { . = 0x0801B000; .text : { *(.text*) *(.rodata*) } /DISCARD/ : { *(.ARM.*) *(.comment) } }
