# Pico-Bad-apple# Bad Apple on a Raspberry Pi Pico + 0.96" OLED

Plays Bad Apple on a plain Pico and an SSD1306 128x64 I2C OLED. The whole
pipeline was built and run from an Android phone (Termux) with no PC.

## How it works

- `conv.py` turns a video into 128x64 1-bit frames at 15 FPS, packed in the
  SSD1306 page layout.
- Each frame is XORed with the previous one and the zero bytes are run-length
  encoded, so only changes are stored. The result is about 650 KB for the full
  3:39 video.
- `mkuf2.py` wraps that file in a UF2 so the Pico's BOOTSEL drive writes it to
  flash at `0x10150000`. No filesystem needed.
- `player.py` reads the data straight from flash, replays the changes onto the
  OLED buffer, and caps playback at 15 FPS.
  

## Wiring

| OLED | Pico |
|------|------|
| VCC  | 3V3  |
| GND  | GND  |
| SDA  | GP0  |
| SCL  | GP1  |

## to play bad apple 
 upload the bad.uf2 and player.py into pico
 ```python 
  import player #run the player.py and display bad apple video
```
I2C runs at 3 MHz, past the 400 kHz spec. On my display 3 MHz worked and 4 MHz
froze, so lower `freq` in `player.py` if yours glitches.

## Steps

The video is not included. Get a copy you have the right to use, then:

```bash
pkg install ffmpeg python          # Termux; use your package manager elsewhere
python conv.py badapple.mp4 bad.bin
python mkuf2.py bad.bin bad.uf2
```

Order matters, because the video lives in the same flash area MicroPython uses
for files:

1. Put MicroPython on the Pico.
2. Optional, if the filesystem is damaged: reformat it.
   ```python
   import os, rp2
   bdev = rp2.Flash()
   os.VfsLfs2.mkfs(bdev)
   os.mount(bdev, '/')
   ```
3. Upload `ssd1306.py` and `player.py` to the Pico.
4. Flash `bad.uf2` last, in BOOTSEL mode, then unplug and replug.
5. In the REPL: `import player`

Don't save files to the Pico after step 4, or they may land on the video.
If playback breaks, flash `bad.uf2` again.

If you see `OSError: 84` when importing, a file got overwritten by the video.
Redo steps 2 to 4.

Set `SIZE` in `player.py` to the size of your `bad.bin`.

## Notes

- Tested on a Pico with 2 MB flash and MicroPython v1.29.0.
- The OLED panel refreshes at about 60 Hz, so a higher frame rate gains nothing
  visible. Storage is the real limit: 30 FPS would roughly double the file.
- The SSD1306 driver is the standard `ssd1306.py` from the MicroPython project.

## License

MIT
