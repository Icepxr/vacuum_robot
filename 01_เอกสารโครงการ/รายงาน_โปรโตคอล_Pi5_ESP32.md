# รายงานการออกแบบและประเมินโปรโตคอล Raspberry Pi 5 ↔ ESP32

**โครงการ:** MRC-001 Vacuum Robot  
**วันที่ประเมิน:** 11 กันยายน 2026  
**สถานะ:** Prototype สำหรับ Web Manual Control — ยังไม่ได้ทดสอบ end-to-end บน Pi 5 และ ESP32 จริง

---

## 1. บทสรุปผู้บริหาร

ระบบแบ่งหน้าที่ให้ Raspberry Pi 5 เป็นคอมพิวเตอร์ระดับสูง รับคำสั่งจาก Web App จัดการกล้อง
OCR เครือข่าย และสถานะรวม ส่วน ESP32 เป็นตัวควบคุม actuator และเป็น safety endpoint ใกล้ฮาร์ดแวร์
ทั้งสองส่วนคุยกันผ่าน UART ระดับลอจิก 3.3 V ที่ 115200 baud โดยใช้ข้อความ ASCII หนึ่งบรรทัดต่อ
หนึ่ง packet และตรวจความเสียหายด้วย CRC-8

แนวทางนี้เหมาะกับต้นแบบ เพราะเข้าใจง่าย ตรวจด้วย Serial Monitor ได้ ใช้ bandwidth ต่ำ และทำให้การควบคุม
มอเตอร์ไม่ขึ้นกับ Wi-Fi โดยตรง หากโทรศัพท์หรือ Pi ขาดการเชื่อมต่อ ESP32 สามารถหยุดมอเตอร์ด้วย watchdog
ของตนเองได้

อย่างไรก็ตาม โปรโตคอลปัจจุบันยังเป็น **prototype** ไม่ใช่ production protocol ประเด็นสำคัญที่สุดคือ ESP32
ยังไม่บังคับลำดับ `sequence`, Pi ยังไม่รอหรือตรวจ ACK ของแต่ละคำสั่ง, ไม่มี protocol version,
คำสั่งขับเป็นเปอร์เซ็นต์ open-loop และช่องควบคุมตรงจาก ESP Web/USB Serial ยังสามารถชนกับคำสั่งจาก Pi ได้
นอกจากนี้ Web App ยังไม่มี authentication จึงไม่ควรเปิดตรงบน Wi-Fi มหาวิทยาลัยก่อนเพิ่ม token และ
source arbitration

**ข้อสรุป:** โครงสร้างพื้นฐานถูกทิศทางและเพียงพอสำหรับการทดสอบยกล้อลอย แต่ต้องปิดประเด็นระดับ P0
ในหัวข้อ 11 ก่อนทดสอบวิ่งบนพื้นหรือใช้งานในพื้นที่ที่มีคน

---

## 2. ขอบเขตของรายงาน

รายงานนี้ประเมินโค้ดปัจจุบันจาก:

- `src/system_main/pi_link.h` และ `pi_link.cpp`
- `src/system_main/main.cpp` และ `config.h`
- `11_pi5_vision/control_app/protocol.py`
- `11_pi5_vision/control_app/serial_gateway.py`
- `11_pi5_vision/control_app/app.py`
- `01_เอกสารโครงการ/system_architecture.md` หัวข้อ 3.7 และ 7

ต้องแยกคำว่า “โปรโตคอลปัจจุบัน” กับ “โปรโตคอลเป้าหมาย” ออกจากกัน:

1. **ปัจจุบัน:** Web Manual Control ใช้ `$D` สั่งเปอร์เซ็นต์ล้อซ้าย/ขวา เพราะ encoder ยังไม่ต่อ
2. **เป้าหมาย:** เมื่อ encoder, PID และ odometry พร้อม จะใช้ `$V` สั่งความเร็วเชิงเส้นและเชิงมุมเป็นหน่วยจริง

---

## 3. ภาพรวมเส้นทางข้อมูล

```text
โทรศัพท์
  │  WebSocket: joystick / cleaning / stop
  ▼
Raspberry Pi 5
  │  FastAPI Web App
  │  Serial Gateway
  │
  │  UART 115200, 3.3 V, ASCII + CRC8
  ▼
ESP32-S3
  │  ตรวจรูปแบบ / CRC / ช่วงค่า
  │  watchdog / actuator logic
  ├── มอเตอร์ล้อซ้ายและขวา
  ├── blower
  ├── แปรง
  └── จอแสดง IP และสถานะลิงก์
```

วิดีโอกล้องและภาพสำหรับ OCR **ไม่ส่งผ่าน UART** แต่ประมวลผลและส่งผ่านเครือข่ายโดย Pi 5
UART ใช้เฉพาะคำสั่ง control, network status, ACK และ telemetry

---

## 4. ชั้นกายภาพและการต่อสาย

| รายการ | ค่า |
|---|---|
| สื่อ | Hardware UART0 |
| ระดับแรงดัน | 3.3 V TTL |
| Baud rate | 115200 |
| รูปแบบ | 8 data bits, no parity, 1 stop bit (`8N1`) |
| Flow control | ไม่มี |
| ESP32 TX | GPIO43 → Pi GPIO15/RXD, physical pin 10 |
| ESP32 RX | GPIO44 ← Pi GPIO14/TXD, physical pin 8 |
| Ground | Pi GND ↔ ESP32 GND ต้องต่อร่วมกัน |
| พอร์ตบน Pi | `/dev/serial0` เป็นค่าเริ่มต้น |

ข้อกำหนดสำคัญ:

- ห้ามต่อ 5 V เข้าขา UART ของ Pi หรือ ESP32
- ต้องไขว้ TX → RX และ RX ← TX
- ต้องปิด Linux serial console แต่เปิด UART hardware บน Pi
- ESP32 ต้อง flash ผ่าน Native USB GPIO19/20 เพื่อไม่ให้ USB-UART bridge แย่ง GPIO43/44
- ควรเดินสาย UART ให้สั้น แยกจากสายมอเตอร์และ blower และมีกราวด์อ้างอิงที่ดี
- ESP32 ROM อาจพ่น boot log ออก UART0 ตอนรีเซ็ต ฝั่ง Pi จึงทิ้งทุกบรรทัดที่ไม่ขึ้นต้นด้วย `#`

UART ระดับ TTL เหมาะกับการเดินสายภายในตัวหุ่น แต่ไม่เหมาะกับสายยาวออกนอกตัวหุ่น หากจำเป็นต้องเดินไกล
หรือผ่านบริเวณรบกวนสูงควรเปลี่ยน physical layer เป็น differential เช่น RS-485 แทน

---

## 5. รูปแบบ packet

รูปแบบทั่วไป:

```text
<prefix><payload>*<CRC_HEX>\n
```

| ส่วน | ความหมาย |
|---|---|
| `$` | Packet จาก Pi ไป ESP32 |
| `#` | Packet จาก ESP32 ไป Pi |
| `payload` | ฟิลด์ ASCII คั่นด้วย comma |
| `*` | จุดเริ่ม CRC |
| `CRC_HEX` | CRC-8 จำนวน 2 ตัวอักษร hexadecimal |
| `\n` | จบ packet |

CRC ใช้ polynomial `0x07`, initial value `0x00` และคำนวณเฉพาะ bytes ของ `payload` ไม่รวม prefix,
เครื่องหมาย `*`, CRC และ newline ค่า check vector มาตรฐาน `123456789` ต้องได้ `0xF4`

ตัวอย่าง packet ที่สร้างจากโค้ดจริง:

```text
$H,101*13
$N,102,CONNECTED,10.25.64.117,8000,-57,Campus_WiFi*C5
$D,103,40,40*FC
$D,104,-25,25*2C
$C,105,1,60*22
$X,106*34
#A,103,OK*6F
#T,500,1,40,40,1,60*6B
```

ESP32 จำกัดความยาวบรรทัดที่ 160 bytes ถ้ายาวเกินกำหนดจะล้าง receive buffer และรอ packet ใหม่

---

## 6. คำสั่ง Pi → ESP32 ที่ใช้ใน prototype

### 6.1 Heartbeat — `$H`

```text
$H,<seq>*CC
```

Pi ส่งทุก 250 ms หรือ 4 Hz เพื่อบอกว่า Serial Gateway ยังทำงานอยู่ ESP32 ตอบ ACK และถือว่าลิงก์ Pi
ยังเชื่อมต่อ หากไม่มี packet ที่ถูกต้องจาก Pi เกิน 1.5 วินาที `piLink.connected()` จะเป็น false

ข้อดีคือแยกสถานะ process/UART ออกจากสถานะ Wi-Fi แต่ heartbeat **ไม่ต่ออายุคำสั่งขับเคลื่อน** ดังนั้น
มอเตอร์จะไม่วิ่งต่อเพียงเพราะ heartbeat ยังมาอยู่

### 6.2 Network announcement — `$N`

```text
$N,<seq>,<status>,<IPv4>,<port>,<rssi>,<label>*CC
```

Pi ส่งทุก 2 วินาที เพื่อให้ ESP32 แสดง URL ของ Web App บน OLED/TFT

| ฟิลด์ | ค่าที่ยอมรับ |
|---|---|
| `status` | `CONNECTED`, `CONNECTING`, `DISCONNECTED`, `AP` |
| `IPv4` | ตัวเลข IPv4 หรือ `-` |
| `port` | 0–65535 |
| `rssi` | -127 ถึง 0 dBm |
| `label` | ASCII ไม่มี comma ยาวไม่เกิน 24 ตัวอักษร |

SSID ถูก sanitize ฝั่ง Pi ก่อนส่ง เพราะ protocol เป็น ASCII CSV และจอไม่มีฟอนต์ Unicode ครบ

### 6.3 Drive — `$D`

```text
$D,<seq>,<left_pct>,<right_pct>*CC
```

`left_pct` และ `right_pct` อยู่ในช่วง -100 ถึง +100:

- ค่าบวก = เดินหน้า
- ค่าลบ = ถอยหลัง
- 0 = หยุดล้อนั้น
- `40,40` = เดินหน้าตรง 40%
- `-25,25` = หมุนซ้ายอยู่กับที่

Web App ส่งคำสั่งขณะจับจอยประมาณทุก 50 ms หรือ 20 Hz หาก ESP32 ไม่ได้รับ `$D` ใหม่ภายใน 500 ms
จะหยุดชุดขับ แม้ heartbeat และ `$N` ยังเข้าปกติ

นี่เป็น open-loop duty command จึงไม่รับประกันความเร็วจริง ล้อซ้าย/ขวาอาจหมุนไม่เท่ากันเมื่อโหลดต่างกัน
เหมาะสำหรับ bring-up และ manual test เท่านั้น

### 6.4 Cleaning — `$C`

```text
$C,<seq>,<suction>,<brush_pct>*CC
```

- `suction` รับ 0 หรือ 1 เนื่องจาก blower ปัจจุบันควบคุมแบบ ON/OFF
- `brush_pct` รับ 0–100

เมื่อ actuator ถูกเปิดจาก Pi และลิงก์ Pi ขาดเกิน 1.5 วินาที ESP32 จะปิดระบบทำความสะอาด หากไม่ต้องการ
พฤติกรรมนี้สามารถตั้ง `STOP_CLEANING_ON_PI_LINK_LOSS=false` ได้ แต่ค่าเริ่มต้นควรเป็น true

### 6.5 Emergency stop — `$X`

```text
$X,<seq>*CC
```

ESP32 หยุดมอเตอร์ขับ blower และแปรงทั้งหมดทันทีในระดับ software และตอบ ACK

`$X` ควรได้รับ priority สูงสุดเสมอ แต่ใน implementation ปัจจุบันยังใช้ parser queue และ main loop เดียวกับ
คำสั่งอื่น จึงยังไม่ใช่ hard real-time emergency stop และไม่สามารถทดแทนสวิตช์ตัดไฟทางกายภาพได้

---

## 7. ข้อมูล ESP32 → Pi

### 7.1 ACK

```text
#A,<seq>,<result>*CC
```

ปัจจุบัน `result` เป็น `OK` หรือ `INVALID` sequence จะตรงกับคำสั่งที่ ESP32 ได้รับ

ข้อจำกัดคือ Pi parser รับ ACK และใช้ยืนยันว่าลิงก์ยังมีข้อมูลเข้า แต่ยังไม่เก็บ pending command,
ไม่จับคู่ ACK กับคำสั่ง และไม่แจ้ง ACK timeout ให้ Web App ดังนั้นการที่ `serial.write()` สำเร็จยังไม่ได้แปลว่า
ESP32 ทำคำสั่งสำเร็จ

### 7.2 Telemetry

```text
#T,<telemetry_seq>,<drive>,<left_pct>,<right_pct>,<suction>,<brush_pct>*CC
```

ESP32 ส่งทุก 500 ms หรือ 2 Hz ปัจจุบันเป็น “commanded state” ไม่ใช่ measured state เพราะ encoder ถูกปิด

ฟิลด์ที่ยังขาดสำหรับใช้งานจริง ได้แก่:

- robot mode และเจ้าของ control lease
- fault code และเหตุผลที่หยุดล่าสุด
- อายุคำสั่ง drive ล่าสุด
- encoder count, measured RPM และ velocity
- battery voltage
- sensor status
- firmware/protocol version
- จำนวน CRC error, overflow และ dropped packet

---

## 8. Timing และ bandwidth

โหลดโดยประมาณในช่วงบังคับต่อเนื่อง:

| Traffic | อัตรา | ขนาดโดยประมาณ | ปริมาณข้อมูล |
|---|---:|---:|---:|
| `$D` drive | 20 Hz | 20–30 B | 400–600 B/s |
| `$H` heartbeat | 4 Hz | 10–16 B | 40–64 B/s |
| `$N` network | 0.5 Hz | 40–70 B | 20–35 B/s |
| `#A` ACK | สูงสุดประมาณ 24.5 Hz | 12–20 B | 294–490 B/s |
| `#T` telemetry | 2 Hz | 25–40 B | 50–80 B/s |

รวมสองทิศทางอยู่ประมาณ 1–1.5 kB/s ในกรณีทั่วไป ขณะที่ UART 115200 8N1 ส่ง payload ทางกายภาพได้
ประมาณ 11.5 kB/s จึงมี headroom มากกว่า 7 เท่า ปัญหาหลักจึงไม่ใช่ bandwidth แต่เป็นการ block main loop,
คิวคำสั่งเก่า และการจัดลำดับคำสั่ง

ค่า timeout ที่สัมพันธ์กัน:

| กลไก | ค่า |
|---|---:|
| Web joystick update | 50 ms |
| Pi heartbeat | 250 ms |
| ESP drive watchdog | 500 ms |
| ESP Pi-link timeout | 1500 ms |
| Telemetry | 500 ms |
| Network announcement | 2000 ms |

500 ms มี margin ประมาณ 10 drive periods จึงทน jitter ได้ดี แต่ระยะหยุดของหุ่นจะเพิ่มตามความเร็ว เช่นที่
0.30 m/s เฉพาะเวลา watchdog 500 ms ทำให้หุ่นเคลื่อนเพิ่มได้ถึง 150 mm ก่อนรวมเวลาเบรก ดังนั้นเมื่อไม่มี
bumper/cliff sensor ควรจำกัดความเร็ว manual และพิจารณาลด timeout หลังวัด jitter จริง

---

## 9. ข้อดี

### 9.1 แบ่งหน้าที่ชัดเจน

Pi ทำงานที่เปลี่ยนแปลงบ่อยและใช้ทรัพยากรสูง เช่น Web, camera และ OCR ส่วน ESP32 อยู่ใกล้ actuator และ
ตัดสินใจหยุดได้เอง จึงไม่ให้ Linux หรือ Wi-Fi เป็น safety controller เพียงชั้นเดียว

### 9.2 ควบคุม actuator ไม่ขึ้นกับเครือข่ายมหาวิทยาลัยโดยตรง

Wi-Fi มีผลเฉพาะโทรศัพท์ถึง Pi แต่ Pi ถึง ESP32 ใช้สาย UART หาก Wi-Fi หลุด ESP32 ยังสามารถหยุดตาม
watchdog ได้โดยไม่ต้องรอ network timeout ระดับ TCP

### 9.3 Debug ง่าย

ข้อความ ASCII อ่านด้วย Serial Monitor หรือ logic analyzer ได้ทันที เหมาะกับช่วงพัฒนาที่ต้องตรวจทิศล้อ,
duty และสถานะ actuator บ่อย

### 9.4 ตรวจจับข้อมูลเสีย

CRC8 ช่วยปฏิเสธ packet ที่เสียจาก noise หรือ framing error ได้ดีกว่าการเชื่อข้อความ UART ตรงๆ

### 9.5 Resynchronization ง่าย

ทุก packet จบด้วย newline หากข้อมูลขาดหรือเกิน parser สามารถทิ้งบรรทัดนั้นและเริ่มใหม่ที่บรรทัดถัดไป
โดยไม่เสีย synchronization ยาวต่อเนื่อง

### 9.6 Bandwidth เหลือมาก

คำสั่งและ telemetry ใช้ไม่ถึงประมาณ 15% ของ link capacity จึงเพิ่มข้อมูลเซนเซอร์และ fault flags ได้อีก
โดยไม่จำเป็นต้องเพิ่ม baud rate

### 9.7 มี safety behavior ขั้นพื้นฐาน

การปล่อยจอย, WebSocket หลุด, Pi process ปิด และสาย UART หลุด ล้วนมีเส้นทางไปสู่การหยุด actuator
โดยไม่พึ่ง encoder

---

## 10. ข้อเสียและข้อจำกัด

### 10.1 ASCII มี overhead และใช้ parser มากกว่า binary

ตัวเลขต้องแปลงไปมาระหว่างข้อความกับ integer และใช้ comma/string processing แม้ bandwidth จะไม่เป็นปัญหา
แต่ใช้ CPU และ heap มากกว่า fixed binary frame

### 10.2 ใช้ Arduino `String` หลายจุด

การสร้าง/ตัด `String` ซ้ำอาจทำให้ heap fragmentation เมื่อรันหลายวัน โดยเฉพาะ network label และ telemetry
ควรเปลี่ยนเป็น fixed-size `char[]`, `snprintf` และ parser ที่ไม่ allocate ในรุ่นใช้งานจริง

### 10.3 ไม่มีการยืนยันการส่งแบบสมบูรณ์

UART ไม่มี retransmission และ Pi ยังไม่รอ ACK จึงรู้เพียงว่าเขียนเข้า OS serial buffer ได้ ไม่รู้แน่ชัดว่า
ESP32 ยอมรับและลงมือทำแล้วหรือไม่

### 10.4 CRC ไม่ใช่ระบบรักษาความปลอดภัย

CRC ตรวจ random error ได้ แต่สร้างใหม่ได้ง่าย จึงไม่ป้องกัน spoofing, replay หรือ Pi ที่ถูกเจาะระบบ

### 10.5 Drive command ยังเป็น open-loop

เปอร์เซ็นต์ PWM ไม่เท่ากับความเร็วจริง และผลเปลี่ยนตามแรงดันแบต พื้น น้ำหนัก และความฝืด

### 10.6 Protocol ปัจจุบันกับสเปกหลักยังไม่ตรงกัน

เอกสารเป้าหมายใช้ `$V`, `$M`, `$S/$E/$R/$P` และ telemetry แบบ FSM แต่ prototype ใช้
`$D/$H/$N/$X` หากไม่กำหนด version และ migration plan จะทำให้ Pi กับ ESP firmware คนละรุ่นสื่อสารผิด

---

## 11. ข้อน่ากังวลและระดับความสำคัญ

| ระดับ | ประเด็น | ผลกระทบ | แนวทางแก้ |
|---|---|---|---|
| **P0** | ESP32 ไม่ตรวจว่า `seq` ใหม่กว่าคำสั่งก่อน | packet เก่าหรือซ้ำอาจถูกนำมาขับมอเตอร์ | เก็บ last accepted sequence แยกตาม source/session และปฏิเสธ duplicate/out-of-order |
| **P0** | Browser ส่ง `clientTime` แต่ Pi ไม่ตรวจอายุ | WebSocket backlog อาจทำให้จอยเก่าถูกส่งทีหลัง | ใช้ latest-only queue และทิ้ง drive command ที่เก่ากว่า 100–150 ms |
| **P0** | มีสามช่องควบคุม ESP พร้อมกัน: Pi UART, ESP Web และ USB Serial | คำสั่งคนละแหล่งแย่งกัน มอเตอร์เปลี่ยนทิศโดยไม่คาดคิด | ทำ command arbiter และ mode `MANUAL_PI`, `LOCAL_TEST`, `AUTO`, `FAULT`; production ปิด ESP Web |
| **P0** | Web ไม่มี authentication บน Wi-Fi มหาวิทยาลัย | ผู้ใช้เครือข่ายคนอื่นอาจเปิดเว็บและยึด control lease | เพิ่ม PIN/token, Origin validation, firewall และไม่ expose port นอก subnet ที่กำหนด |
| **P0** | ramp มอเตอร์เริ่มต้นใช้ loop และ `delay()` ถึงประมาณ 300 ms | UART parser, ACK และ watchdog ถูก block | เปลี่ยน ramp เป็น non-blocking state machine อัปเดตตามเวลา |
| **P0** | ยังไม่ได้ทดสอบ UART และ watchdog บนฮาร์ดแวร์จริง | safety behavior อาจไม่ตรงกับที่ออกแบบ | ทดสอบยกล้อลอย ถอด TX/RX, kill Pi process, ปิด Wi-Fi และวัดเวลาหยุดจริง |
| **P1** | Pi ไม่ติดตาม ACK/NACK | UI อาจบอกว่าสั่งแล้วทั้งที่ ESP ปฏิเสธ | pending-command table, ACK timeout, error propagation ไปหน้าเว็บ |
| **P1** | ไม่มี protocol/firmware version handshake | firmware คนละรุ่นอาจตีความ packet ต่างกัน | เพิ่ม `$HELLO,<seq>,<version>,<capabilities>` และปฏิเสธ major version ที่ไม่ตรง |
| **P1** | ACK ไม่มี command type และ reason code มาตรฐาน | debug ยากเมื่อ sequence wrap/restart | ตอบ `#A,<seq>,<type>,OK` หรือ `#N,<seq>,<type>,<reason>` |
| **P1** | Telemetry เป็นค่าที่สั่ง ไม่ใช่ค่าที่วัด | UI อาจแสดงว่าล้อหมุนทั้งที่มอเตอร์ติดขัด | หลังต่อ encoder เพิ่ม measured RPM/current/fault flags |
| **P1** | ไม่มี explicit session ID | Pi restart แล้ว sequence เริ่มใหม่ อาจชน last sequence | ใช้ boot/session ID ใน HELLO หรือ reset sequence window เมื่อ session เปลี่ยน |
| **P1** | CRC error ถูกทิ้งเงียบ | หาสายรบกวนหรือ baud mismatch ยาก | เพิ่ม counter และส่ง diagnostics ใน telemetry โดยไม่ ACK packet เสีย |
| **P1** | IPv4 validator ESP ตรวจเพียงรูปแบบคร่าวๆ | ยอมรับเลข octet เกิน 255 ได้ | parse octet ทั้งสี่และตรวจ 0–255 หรือไม่ใช้ IP เพื่อการควบคุมใดๆ |
| **P1** | `$X` อยู่ใน main loop เดียวกับ display/ramp | STOP อาจช้าถ้า loop ถูก block | เอา blocking code ออกทั้งหมด; พิจารณา task/queue priority สูงสำหรับ stop |
| **P2** | Label จำกัด ASCII 24 ตัว | SSID ภาษาไทยแสดงไม่ได้ | ยอมรับเป็นข้อจำกัดของจอ หรือส่ง display alias แยกจาก SSID จริง |
| **P2** | ไม่มี hardware flow control | RX buffer อาจล้นหากเพิ่ม traffic มาก | รักษา traffic ต่ำ, ใช้ ring buffer/counters; ยังไม่จำเป็นต้องเพิ่ม RTS/CTS |

### ประเด็นที่น่ากังวลที่สุด

ข้อที่มีความเสี่ยงมากที่สุดไม่ใช่ CRC หรือ baud rate แต่คือ **command ownership และ freshness** กล่าวคือ
ต้องตอบให้ได้ตลอดเวลาว่า “ตอนนี้ใครมีสิทธิ์ควบคุม” และ “คำสั่งนี้ยังใหม่พอที่จะใช้หรือไม่” ถ้าไม่มีกติกานี้
แม้ UART จะส่งข้อมูลถูกทุก byte หุ่นก็ยังสามารถเคลื่อนผิดคำสั่งได้

---

## 12. วิเคราะห์ failure mode

| เหตุการณ์ | พฤติกรรมปัจจุบัน | ผลที่ต้องการ |
|---|---|---|
| ปล่อยนิ้วจากจอย | Web ส่ง `$D,...,0,0` | หยุดทันที |
| WebSocket หลุด แต่ Pi ยังทำงาน | `finally` ส่ง `$X` | หยุดทุก actuator |
| Wi-Fi หลุดและ Pi ส่ง `$X` ไม่ทัน | `$D` ขาด → drive timeout 500 ms | ล้อหยุด; cleaning ปิดเมื่อ Pi link ขาด |
| Pi process crash | heartbeat และ `$D` ขาด | drive หยุด 500 ms, cleaning ปิดประมาณ 1.5 s |
| Pi ดับหรือสาย UART หลุด | เหมือน Pi process crash | ESP ต้องอยู่รอดและหยุดเอง |
| Packet CRC ผิด | ESP ทิ้ง packet | คำสั่งไม่ถูกใช้; ถ้าต่อเนื่อง drive watchdog หยุด |
| ESP reboot | output ถูกสั่ง LOW ตั้งแต่ต้น setup | Pi ทิ้ง boot text และกลับมา handshake ใหม่ |
| Packet ซ้ำ/ย้อนลำดับ | ปัจจุบัน ESP ยังดำเนินการ | ต้องปฏิเสธหลังเพิ่ม sequence policy |
| มือถือสองเครื่องเปิดเว็บ | Pi ยอมให้ controller แรกเท่านั้น | เครื่องที่สองดู telemetry ได้แต่สั่งไม่ได้ |
| ผู้โจมตีเปิดเว็บก่อนเจ้าของ | สามารถยึด controller slot | ต้องมี authentication ก่อน control lease |
| Display หรือ OLED เสีย | control ยังควรทำงาน | แสดง error ผ่าน log แต่ไม่ block actuator loop |
| UART มี noise จากมอเตอร์ | CRC ช่วยทิ้ง packet เสีย | นับ error, ปรับสาย/กราวด์ และ watchdog หยุดอย่างปลอดภัย |

---

## 13. โปรโตคอลปัจจุบันเทียบกับโปรโตคอลเป้าหมาย

| เรื่อง | Prototype ปัจจุบัน | เป้าหมายหลัง encoder/PID |
|---|---|---|
| Drive | `$D,left_pct,right_pct` | `$V,v_mm_s,w_mrad_s` |
| Feedback | commanded percentage | measured velocity, encoder, odometry |
| Mode | ไม่มีใน packet | MANUAL/AUTO/LOCAL_TEST/FAULT |
| Mast | ยังไม่มี | `$M,0|1` พร้อม interlock |
| Fault handling | `$X` และ watchdog | soft stop, E-stop, reset fault, NACK reason |
| Versioning | ไม่มี | HELLO + protocol version + capabilities |
| Reliability | ACK ส่งกลับแต่ Pi ไม่ติดตาม | pending ACK, timeout, diagnostics |
| Security | อาศัย physical UART และ open Web | authenticated Web control + source lease |

เมื่อเปลี่ยนไป `$V` ไม่ควรใช้เปอร์เซ็นต์ PWM จาก Pi อีก Pi ควรส่ง motion setpoint ในหน่วยจริง แล้ว ESP32
ทำ PID, acceleration limiting และ safety clamp เอง เพื่อให้พฤติกรรมคงที่แม้แรงดันแบตและพื้นเปลี่ยน

---

## 14. ข้อเสนอรูปแบบ Protocol V1 ที่ควรล็อกก่อนใช้งานจริง

ควรเพิ่ม handshake โดยยังรักษา ASCII/CRC เดิมไว้:

```text
$HELLO,<seq>,1,<session_id>,<requested_mode>*CC
#HELLO,<seq>,1,<firmware>,<capability_bits>*CC
```

ทุก command ที่เปลี่ยน actuator ควรมี:

```text
<type>,<seq>,<session_id>,<ttl_ms>,<parameters...>
```

กติกา:

1. ESP รับคำสั่งเฉพาะ session ที่ถือ control lease
2. `seq` ต้องใหม่กว่าค่าล่าสุดตามกติกา wrap-around ที่กำหนด
3. ถ้า packet เกิน `ttl_ms` หรือไม่มี clock sync ให้ Pi ตรวจอายุก่อนส่งและ ESP ใช้ receive age/watchdog
4. STOP ยอมรับจากทุก authenticated/physical source และมี priority สูงสุด
5. คำสั่งที่ไม่ผ่านต้องตอบ NACK พร้อม reason code
6. protocol major version ไม่ตรงกันต้องไม่อนุญาต motion
7. telemetry ต้องบอก active source, mode, fault และ command age

ไม่จำเป็นต้องเปลี่ยนเป็น binary ในทันที การแก้ ownership, freshness, non-blocking control และ security มีผลต่อ
ความปลอดภัยมากกว่าการลดจำนวน byte

---

## 15. แผนทดสอบรับรองโปรโตคอล

### 15.1 ทดสอบ parser โดยไม่ต่อ actuator

- ส่ง packet ถูกต้องทุกชนิดและตรวจ ACK
- เปลี่ยน CRC ทีละ bit ต้องถูกทิ้ง
- ส่ง field ขาด/เกิน, ค่าติดลบผิดตำแหน่ง, ค่านอกช่วง
- ส่งบรรทัดเกิน 160 bytes แล้ว packet ถัดไปต้องกลับมารับได้
- ส่ง ESP boot text ปนกับ telemetry แล้ว Pi ต้องไม่ crash
- ทดสอบ sequence ใกล้จุด wrap หลังเพิ่ม freshness policy

### 15.2 ทดสอบยกล้อลอย

- สั่ง `40,40`, `-40,-40`, `-25,25`, `25,-25`
- ปล่อยจอยและวัดเวลาถึง PWM เป็นศูนย์
- ถอดสาย Pi TX ขณะล้อหมุน ต้องหยุดไม่เกิน timeout ที่กำหนด
- kill process Web/UART บน Pi และวัดเวลาหยุด
- ปิด Wi-Fi โทรศัพท์ แต่ให้ Pi ทำงานต่อ และตรวจเส้นทาง `$X`/watchdog
- เปิด blower/brush แล้วถอด UART ตรวจว่าปิดตาม configuration

### 15.3 ทดสอบบนพื้นแบบจำกัดพื้นที่

- จำกัดความเร็วต่ำและมีคนพร้อมตัดไฟจริง
- วัด round-trip time, command age และระยะหยุดสูงสุด
- เปิด blower และ drive พร้อมกันเพื่อสร้าง electrical noise สูงสุด
- เก็บจำนวน CRC error และ dropped packet อย่างน้อย 30 นาที
- ทดสอบ Wi-Fi มหาวิทยาลัยช่วงคนใช้งานมาก ไม่ใช่เฉพาะช่วงเครือข่ายว่าง

### 15.4 เกณฑ์ผ่านขั้นต่ำที่เสนอ

- ไม่มี actuator เคลื่อนจาก packet CRC ผิดหรือค่าหลุดช่วง
- drive หยุดภายในค่าที่กำหนดทุกครั้งเมื่อ `$D` ขาด
- ไม่มี stale/duplicate command ถูกใช้หลังเพิ่ม sequence policy
- STOP ไม่ถูกคำสั่ง queued ก่อนหน้ากลับมา override
- Pi และ ESP คนละ protocol major version ต้องไม่อนุญาต motion
- ผู้ใช้ที่ไม่ผ่าน authentication เปิดเว็บดูได้ตามสิทธิ์ แต่ควบคุม actuator ไม่ได้

---

## 16. ลำดับการแก้ไขที่แนะนำ

### ก่อนทดสอบวิ่งบนพื้น

1. เพิ่ม command arbiter และปิด ESP Web control ใน production mode
2. บังคับ sequence/freshness และใช้ latest-only joystick queue
3. เปลี่ยน motor ramp เป็น non-blocking
4. เพิ่ม Web authentication/token และ Origin validation
5. ทำ hardware test UART/watchdog โดยยกล้อลอย

### ก่อนรวมโหมดอัตโนมัติ

6. เพิ่ม HELLO, protocol version, session ID และ capability negotiation
7. เพิ่ม ACK tracking/NACK reason ไปถึงหน้าเว็บ
8. เปิด encoder/PID และย้าย drive command จาก `$D` ไป `$V`
9. เพิ่ม mode/FSM/fault/encoder/battery ใน telemetry
10. เพิ่ม counters และ log สำหรับ CRC error, overflow, reconnect และ watchdog stop

### ก่อนใช้งานภาคสนาม

11. ทดสอบ electrical noise ขณะ drive + blower + brush ทำงานพร้อมกัน
12. ทดสอบ Wi-Fi loss, Pi crash, ESP reset และ brownout ซ้ำหลายรอบ
13. วัด latency และระยะหยุดจริงที่ความเร็วทุกระดับ
14. มีสวิตช์ตัดกำลัง actuator ทางกายภาพที่ไม่พึ่ง software

---

## 17. ข้อสรุป

โปรโตคอล UART แบบ ASCII + CRC8 ที่เลือกมีความเหมาะสมกับ MRC-001 ในช่วงพัฒนา เพราะเรียบง่าย ตรวจสอบง่าย
และมี bandwidth เหลือมาก การให้ ESP32 เป็นผู้ถือ watchdog และ safety ใกล้ actuator เป็นการแบ่งระบบที่ถูกต้อง
และช่วยลดผลกระทบจาก latency หรือการหลุดของ Wi-Fi มหาวิทยาลัย

สิ่งที่ต้องพัฒนาต่อไม่ใช่การเพิ่ม baud rate หรือรีบเปลี่ยนเป็น binary แต่คือการทำให้ ESP32 รู้แน่ชัดว่า
**ใครเป็นเจ้าของคำสั่ง คำสั่งใหม่แค่ไหน และเมื่อใดต้องปฏิเสธ** พร้อมทำให้ STOP/watchdog ทำงานได้แม้ส่วนอื่น
ของ firmware กำลังยุ่ง เมื่อเพิ่ม sequence enforcement, session/version handshake, command arbiter,
non-blocking motor control และ Web authentication แล้ว โปรโตคอลนี้จะเป็นฐานที่แข็งแรงสำหรับต่อยอดไปสู่
closed-loop velocity, autonomous mission และ telemetry เต็มรูปแบบได้
