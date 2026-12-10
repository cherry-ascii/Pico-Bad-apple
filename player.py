# MicroPython player. Reads the frame stream straight from flash.
from machine import Pin, I2C
import ssd1306, time, uctypes

i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=3000000)  # OLED on GP0 (SDA) / GP1 (SCL)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
buf = oled.buffer

SIZE = 671510                 # size of bad.bin in bytes (change to match yours)
data = uctypes.bytearray_at(0x10150000, SIZE)
FT = 1000 // 15               # frame time in ms (video is 15 FPS)

p = 0
while p < SIZE:
    t0 = time.ticks_ms()
    end = p + 2 + (data[p] | (data[p + 1] << 8))
    p += 2
    pos = 0
    while p < end:
        b = data[p]
        if b == 0:            # skip run of unchanged bytes
            pos += data[p + 1]
            p += 2
        else:                 # changed byte: XOR onto the display buffer
            buf[pos] ^= b
            pos += 1
            p += 1
    oled.show()
    dt = time.ticks_diff(time.ticks_ms(), t0)
    if dt < FT:
        time.sleep_ms(FT - dt)
