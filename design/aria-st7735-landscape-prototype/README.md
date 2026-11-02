# ARIA · ST7735 landscape state prototype

ต้นแบบหน้าเว็บสำหรับเปรียบเทียบการจัดวางข้อมูลบนจอ ST7735 แนวนอน 160×128 โดยใช้ภาษาภาพจาก `../aria-co2-ring-concept.html` และรายการ 21 สถานะจาก `../aria-round-display-preview.html` / `../../src/robot/tft.cpp`

## เปิดดู

เปิด `index.html` ตรง ๆ ได้ หรือจาก root ของ repository รัน:

```sh
python3 -m http.server 8766
```

แล้วเปิด `http://127.0.0.1:8766/design/aria-st7735-landscape-prototype/`

## แนวหน้าจอ

- `?variant=A` — Orbit rail: HUD ด้านบน, ค่า CO₂ ซ้าย, secondary metrics ขวา
- `?variant=B` — Signal split: HUD เป็น rail แนวตั้ง, พื้นที่ข้อมูลอยู่ด้านขวา
- `?variant=C` — Edge frame: กรอบสถานะรอบจอ ใกล้แนวคิดวงแหวนเดิมที่สุด

ใช้ปุ่มลูกศรในแถบล่างหรือปุ่ม `←` / `→` บนคีย์บอร์ดเพื่อสลับแนว จอทุกใบเป็น SVG viewBox 160×128 และหน้าเว็บไม่มี network request, คำสั่งหุ่น หรือการแก้เฟิร์มแวร์
