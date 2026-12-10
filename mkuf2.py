"""Wrap a binary file in a UF2 that writes it to flash at BASE (RP2040).

Usage: python mkuf2.py bad.bin bad.uf2
"""
import struct, sys

src, out = sys.argv[1], sys.argv[2]
BASE = 0x10150000  # must match the address in player.py

d = open(src, "rb").read()
d += bytes(-len(d) % 256)
n = len(d) // 256
with open(out, "wb") as f:
    for i in range(n):
        f.write(struct.pack("<IIIIIIII", 0x0A324655, 0x9E5D5157,
                            0x2000, BASE + i * 256, 256, i, n, 0xE48BFF56))
        f.write(d[i * 256:(i + 1) * 256] + bytes(220))
        f.write(struct.pack("<I", 0x0AB16F30))
print(n, "blocks")
