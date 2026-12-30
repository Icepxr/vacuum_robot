# MRC-001 Web Control บน Raspberry Pi 5

เว็บนี้รวมจอย ค่าสถานะ actuator และช่องภาพจาก MediaMTX แล้วส่งคำสั่งจริงไป ESP32
ผ่าน hardware UART พร้อม CRC8 โดย Pi จะส่ง IP ปัจจุบันไปแสดงบนจอของ ESP32 ทุก 2 วินาที

## ต่อสาย UART

ห้ามต่อ 5 V ระหว่างบอร์ด และต้องต่อกราวด์ร่วมกัน

| Raspberry Pi 5 | ESP32-S3 |
|---|---|
| GPIO14 / TXD, pin 8 | GPIO44 / RX |
| GPIO15 / RXD, pin 10 | GPIO43 / TX |
| GND, pin 6 | GND |

ทั้งสองฝั่งใช้ `115200 8N1` และ ESP32 ต้อง flash ผ่าน Native USB GPIO19/20 เท่านั้น

## เปิด UART บน Pi

รัน `sudo raspi-config` แล้วเลือก Interface Options → Serial Port:

- Login shell over serial: **No**
- Serial port hardware: **Yes**

จากนั้น reboot และตรวจว่า `/dev/serial0` มีอยู่

## ติดตั้งและทดลอง

```bash
cd ~/vacuum_robot/11_pi5_vision
python3 -m venv .venv --system-site-packages
.venv/bin/pip install -r requirements-control.txt
.venv/bin/uvicorn control_app.app:app --host 0.0.0.0 --port 8000
```

เมื่อ Pi ได้ IP จอ ESP32 จะแสดง `<IP>:8000` จากนั้นให้มือถือที่อยู่ Wi-Fi เดียวกันเปิด URL นั้น

เฟิร์มแวร์ตั้ง `DISPLAY_KIND=AUTO`: ถ้าพบ SSD1306 ที่ address `0x3C` บน SDA GPIO8 / SCL
GPIO9 จะใช้ OLED 128x64 อัตโนมัติ ถ้าไม่พบจะใช้ TFT GC9A01 ตาม pin map เดิม
(SCK38, MOSI39, DC40, CS47) สามารถบังคับชนิดจอหรือปิดจอได้ใน `src/system_main/config.h`

ถ้า serial ของ Pi เป็นชื่ออื่น:

```bash
MRC_SERIAL_PORT=/dev/ttyAMA0 .venv/bin/uvicorn control_app.app:app --host 0.0.0.0 --port 8000
```

## ให้เปิดเองตอนบูต

ไฟล์ `deploy/mrc-control.service` สมมติว่า user ชื่อ `pi` และ repository อยู่ที่
`/home/pi/vacuum_robot` ถ้าต่างจากนี้ให้แก้ `User`, `WorkingDirectory` และ `ExecStart` ก่อน

```bash
sudo cp deploy/mrc-control.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now mrc-control
sudo systemctl status mrc-control
```

## กล้อง

หน้าเว็บคาดว่า MediaMTX WebRTC อยู่ที่ `http://<IP-Pi>:8889/cam/` ถ้า URL ต่างออกไปให้ตั้ง:

```bash
MRC_CAMERA_URL=http://<IP-Pi>:8889/<path>/
```

เว็บและ UART ใช้งานได้แม้ยังไม่ได้เปิด MediaMTX ภาพจะยังไม่ขึ้นเท่านั้น OCR ต้องรันเป็น worker
แยกและไม่ควร block web/UART process

## รูปแบบข้อความ Pi → ESP32

ทุกบรรทัดเป็น ASCII และ CRC คำนวณเฉพาะข้อความระหว่าง `$` กับ `*`:

```text
$H,<seq>*CC
$N,<seq>,CONNECTED,<IPv4>,<port>,<rssi>,<label>*CC
$D,<seq>,<left -100..100>,<right -100..100>*CC
$C,<seq>,<suction 0|1>,<brush 0..100>*CC
$X,<seq>*CC
```

ESP32 ส่ง ACK และ telemetry กลับด้วย prefix `#` และทิ้งข้อความ boot ที่ไม่มี prefix นี้

## Safety ที่มีแล้ว

- เว็บยอมให้มีผู้ควบคุมพร้อมกันหนึ่งเครื่อง
- ปล่อยจอยจะส่งความเร็วศูนย์
- WebSocket หลุดจะส่ง STOP ALL
- ESP32 หยุดชุดขับถ้าไม่ได้รับคำสั่ง `$D` ใหม่ภายใน 500 ms
- คำสั่ง `$X` หยุด actuator ทั้งหมดทันที

การเห็น IP แต่เปิดเว็บไม่ได้ มักหมายถึง Wi-Fi มหาวิทยาลัยเปิด client isolation กรณีนั้นต้องใช้
Hotspot ส่วนตัวหรือ travel router; การแสดง IP ไม่สามารถข้ามนโยบายเครือข่ายได้
