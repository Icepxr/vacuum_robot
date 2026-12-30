# GC9A01 240 x 240 standalone test

Target detected on COM3: ESP32-D0WD-V3 (classic ESP32, not ESP32-S3).
This test uses its own PlatformIO config and pin map.

Disconnect USB/power before wiring:

| Display pin | ESP32 pin |
| --- | --- |
| VCC | 3V3 |
| GND | GND |
| SCL / SCK / CLK | GPIO18 |
| SDA / DIN / MOSI | GPIO23 |
| CS | GPIO21 |
| DC | GPIO22 |
| RST / RES | GPIO19 |
| BL / BLK (if present) | 3V3 |

The SDA/SCL labels here mean SPI signals, not I2C. No MISO is required.
This assumes a GC9A01 module with a 3.3 V supply/backlight input.

Build and flash from the project root:

```powershell
pio run -c platformio-display-test.ini -t upload --upload-port COM3
pio device monitor -p COM3 -b 115200
```

The display repeats red, green, blue, white, black, color bars, and an
animated counter/dot. The serial log records each stage. A serial log alone
does not confirm that the physical display works; inspect the screen.
If blank, check power, BL, common GND, and all five signal wires above,
then press EN/reset. For unstable images, shorten the wires or lower the
SPI speed in `lcd.begin(20000000)` to `10000000`.
