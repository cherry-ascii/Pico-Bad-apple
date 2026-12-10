"""Convert a video to a delta + RLE frame stream for a 128x64 SSD1306 OLED.

Usage: python conv.py input.mp4 bad.bin
Needs ffmpeg on PATH.
"""
import subprocess, sys

src, out = sys.argv[1], sys.argv[2]
W, H, FPS = 128, 64, 15

p = subprocess.Popen(
    ["ffmpeg", "-loglevel", "error", "-i", src,
     "-vf", f"fps={FPS},scale={W}:{H}",
     "-f", "rawvideo", "-pix_fmt", "gray", "-"],
    stdout=subprocess.PIPE)

prev = bytes(1024)
n = 0
with open(out, "wb") as f:
    while True:
        raw = p.stdout.read(W * H)
        if len(raw) < W * H:
            break
        # pack into SSD1306 page layout: 8 pages x 128 bytes, bit0 = top pixel
        cur = bytearray(1024)
        for pg in range(8):
            for x in range(W):
                v = 0
                for b in range(8):
                    if raw[(pg * 8 + b) * W + x] > 127:
                        v |= 1 << b
                cur[pg * W + x] = v
        # XOR against previous frame, run-length encode the zero bytes
        enc = bytearray()
        z = 0
        for i in range(1024):
            d = cur[i] ^ prev[i]
            if d == 0:
                z += 1
                if z == 255:
                    enc += bytes((0, 255))
                    z = 0
            else:
                if z:
                    enc += bytes((0, z))
                    z = 0
                enc.append(d)
        if z:
            enc += bytes((0, z))
        f.write(len(enc).to_bytes(2, "little"))  # frame length
        f.write(enc)
        prev = cur
        n += 1
print(n, "frames")
