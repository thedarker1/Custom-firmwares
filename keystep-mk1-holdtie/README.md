# KeyStep mk1 Hold-to-Tie

**Warning: unofficial firmware mod. It can brick your KeyStep. Use entirely at your own risk.**
No warranty, no support. Not made, approved or supported by Arturia.

In step record, hold a note for about two steps and it is saved as two tied steps.
This repository holds a patcher and its source. It contains no Arturia firmware.

## Install (Mac)

1. Back up your sequences and settings in MIDI Control Center.
2. Put `keystep_holdtie_patch.py` and your official `keystep_Firmware_Update__1_0_28.led`
   in Downloads. Keep that original as your way back.
3. In Terminal:

       cd ~/Downloads
       python3 keystep_holdtie_patch.py keystep_Firmware_Update__1_0_28.led

4. It should say Done and create `keystep_1_0_28_holdtie.led`.
5. Unplug the KeyStep, hold Record + Stop + Play while plugging in USB, and update
   with the new file in MIDI Control Center.

## Use

With the Rec light off: hold Tap (count to 2), hold Stop (count to 2), release Stop,
watch the Rec light, release Tap. Two flashes = hold-to-tie on. One flash = normal.
It starts in normal mode at every power-up.

Set Time Div to 1/4 for one step per beat. Hold length follows the Rate knob's tempo,
even with an external clock. Shift + Rec appends.

## Testing

Tried on one KeyStep mk1: both step-record modes and the mode switch. CV/Gate,
DIN MIDI, pedal and many other functions have not been separately tested.

## Licence and links

GPL-3.0-or-later, see the LICENSE file or https://www.gnu.org/licenses/gpl-3.0.txt

Analysis notes and tools used: https://github.com/meukmachine/KeyStep-mk1-hacks

Arturia firmware and manuals: https://www.arturia.com/products/hybrid-synths/keystep/resources

Never share `.led` files: they contain Arturia's firmware.
