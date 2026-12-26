#!/usr/bin/env python3
"""
KeyStep mk1 hold-to-tie patcher (unofficial, not made or supported by Arturia).

Applies the mod to YOUR OWN copy of the official firmware file. This script
contains no Arturia firmware.

SPDX-License-Identifier: GPL-3.0-or-later
Copyright (C) 2026 thedarker1
This program is free software: you can redistribute it and/or modify it under
the terms of the GNU General Public License, version 3 or later. It comes with
NO WARRANTY; use it entirely at your own risk. It can brick your device.
Licence: https://www.gnu.org/licenses/gpl-3.0.txt
Analysis notes and tools: https://github.com/meukmachine/KeyStep-mk1-hacks

    python3 keystep_holdtie_patch.py keystep_Firmware_Update__1_0_28.led

Writes keystep_1_0_28_holdtie.led next to the input. The input is not changed.
"""
import hashlib
import pathlib
import re
import sys

STOCK_SHA256 = "d179f3bd8f16c8850d750da583d7104796dbd3d526160a2a42465a5cd2717fc4"
PATCHED_SHA256 = "a27f11dcdc19846d30170eada9ee99aedea03758480511f00cd4655c50e2b4c7"

BASE, CODE_AT = 0x08004000, 0x0801B000
HEADER, DATA, FOOTER, TAIL = 18, 0x800, 12, 12
FRAME = HEADER + DATA + FOOTER

HOOKS = {  # address: branch into the new code
    0x080151C0: "05f01ebf",
    0x0800F3A0: "0bf0f8be",
    0x0800F7F0: "0bf024bd",
    0x08013B54: "07f098bb",
}

CODE = bytes.fromhex(
    "f0b503af2de9000f81b04bf2000bc2f2000bdbf840304cf2de02cbf207029342044608d00020"
    "cbf82c00cbe90800cbf80000cbe90f02dbf8200045f24562c4f6494290421dd1258a668a94f8"
    "178094f81aa0204600f060f9d4f83090208a618ab54216d1884228d07020c2f200000068617d"
    "c9b999f80314c90715d199f8001413e0204601b0bde8000fbde8f04000f043b9884211d15aea"
    "080001d1a07e80b10020cbf8000008e0002145f23142c4f65402cbe90020cbf8081001b0bde8"
    "000ff0bd702041f28074c2f20000c2f20004d0f8008094f848102046f3f7a1fbdbf8001045f2"
    "3142c4f654029142e5d1e2890021002acbf80010dfd0dbf8083099f8001401338b42d8d14ef6"
    "4803c0f2010358439042d1d3dbf80430b0fbf2f0a8eb030202eb5002b2fbf0f2c1f141008242"
    "38bf10460228c0d3a1f1010c4fea0c1619f90630002bb8d409eb01134e440124002500bf725d"
    "5a550135102dfad10134844203f11003f3d399f80464431e012e18bf013109eb01110f390026"
    "0a78013642f080029e4201f8102bf7d3604489f8000492e7b0b502af4bf20001c2f200010b6c"
    "4cf2de02cbf20702934206d00023cb62c1e908330b60c1e90f327024437bc2f2000442682468"
    "062b07d0042b1bd145f24562c4f64942ca6315e0cb6b45f2456cc4f6494c63450ed192f826e0"
    "cb6a012525ea5e1e23b18b6b934208bf91f834e0bef1000f03d0bde8b04000f088b8086a0425"
    "b0eb0c0318bf63464ff0000e604508bf0225681cc1e9083cc1e90a50c1e90c4e8a63c1f800e0"
    "b0bd4bf20001c2f200010b6c4cf2de02cbf20702934206d00023cb62c1e908330b60c1e90f32"
    "427b062a05d0042a04bf0022ca6300f05bb84a6a45f24563c4f649439a4202bf002048627047"
    "f2e7f0b503af4df804bd4cf2de064bf200050446cbf20706c2f2000500f045f8286cb04206d0"
    "0020e862c5e908002860c5e90f06a86ba04228d17020c2f200000268e86a811f11f1050f1fd3"
    "a96a2b6b091a0131d21a40f2dc534b439a4215d30138e862686b1ebf01f00101484080f00100"
    "00280ad4b0fa80f04209204605215df804bbbde8f040f8f7ebbb5df804bbf0bd13b50446f9f7"
    "52bffeb50446f4f73eb838b50446f4f762ba70b50546f8f710bc"
)


def checksum(data):
    return (-sum(data) & 0xFFFF).to_bytes(2, "little")


def patch(raw):
    if hashlib.sha256(raw).hexdigest() != STOCK_SHA256:
        sys.exit("This is not the unmodified 1.0.28 firmware file. Nothing was written.")

    count = (len(raw) - TAIL) // FRAME
    frames = [bytearray(raw[i * FRAME:(i + 1) * FRAME]) for i in range(count)]
    tail = bytearray(raw[count * FRAME:])
    image = bytearray(b"".join(f[HEADER:HEADER + DATA] for f in frames))

    image[CODE_AT - BASE:CODE_AT - BASE + len(CODE)] = CODE
    for address, branch in HOOKS.items():
        image[address - BASE:address - BASE + 4] = bytes.fromhex(branch)
    image[-2:] = checksum(image[:-2])  # whole-image checksum

    for i, frame in enumerate(frames):
        frame[HEADER:HEADER + DATA] = image[i * DATA:(i + 1) * DATA]
        if i < count - 1:
            frame[-2:] = checksum(frame[2:-2])
    tail[-2:] = checksum((frames[-1] + tail)[2:-2])  # last frame ends in the tail

    result = b"".join(bytes(f) for f in frames) + bytes(tail)
    if hashlib.sha256(result).hexdigest() != PATCHED_SHA256:
        sys.exit("Result does not match the tested build. Nothing was written.")
    return result


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1])
    raw = bytes.fromhex(re.sub(rb"\s+", b"", source.read_bytes()).decode("ascii"))
    target = source.with_name("keystep_1_0_28_holdtie.led")
    if target == source:
        sys.exit("Give the original Arturia file, not the patched one.")
    target.write_text(patch(raw).hex().upper(), encoding="ascii")
    print("Done:", target)


if __name__ == "__main__":
    main()
