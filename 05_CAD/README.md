# 05_CAD — แบบไหนคือรุ่นล่าสุด

> **รุ่นไหนล่าสุดและอยู่เครื่องไหน ให้ยึดหน้า [00_รุ่นล่าสุดคืออะไร.md](../00_รุ่นล่าสุดคืออะไร.md)** · CAD รุ่น R2–R7_v2 ไม่ได้อยู่ใน git ลิงก์ที่ชี้ไปหาจึงเปิดบน GitHub ไม่ได้

**ใช้ [`ARIA_R7_v2/`](ARIA_R7_v2/README.md)** (28 ธ.ค. 2026) เป็นแบบตัวถังรุ่นถัดไป ยังไม่ได้พิมพ์หรือประกอบ

> ⚠ ไฟล์หลักของ R7_v2 อยู่บนเครื่อง Windows `E:\ARIA_V2_CAD\ARIA_R7_v2` ชุดบน Mac นี้เก่ากว่า (เทียบเมื่อ 28 ธ.ค. 2026) ก่อนพิมพ์ให้ใช้ชุดบน Windows

| รุ่น | โฟลเดอร์หรือไฟล์ | สถานะ |
|---|---|---|
| **R7_v2** | [`ARIA_R7_v2/`](ARIA_R7_v2/README.md) | **ล่าสุด 28 ธ.ค. 2026** แก้เซนเซอร์และที่วางบอร์ดไฟ · `.SLDPRT` 89 ไฟล์อยู่บน Windows `E:\ARIA_V2_CAD\ARIA_R7_v2\CAD\` (ตรวจ 30 ธ.ค. 2026) |
| R7 | [`ARIA_R7/`](ARIA_R7/README.md) | ฐานของ R7_v2 · `.SLDPRT` ครบ 92 ไฟล์ · กรรไกรสั้น 55 mm ประตูซ้ายขวา |
| R6 | บนเครื่อง Windows `E:\ARIA_V2_CAD\ARIA_R5\ARIA_R6_CAD\` | แทนด้วย R7 |
| R5 | [`ARIA_R2-R5_old/`](ARIA_R2-R5_old/) → `ARIA_Visor_R5/`, `ARIA_R5_Latest/`, `ARIA_R5_SolidWorks/`, `ARIA_R5_Exploded/`, `ARIA_R5_Engineering_A/`, `ARIA_R5_renders/` | แทนด้วย R7 · เก็บไว้เพราะภาพหุ่นบนเว็บ (`design/r5-turntable/`) ยังเรนเดอร์จาก `ARIA_Visor_R5` |
| R4, R2 | `ARIA_R2-R5_old/` → `ARIA_Low_R4/`, `ARIA_Modular_R2/` | เก่า · ยังเป็นไฟล์ต้นทางของสคริปต์ R5 · โฟลเดอร์ใน `ARIA_R2-R5_old/` อ้างกันด้วย `../` ให้อยู่ด้วยกันเสมอ |
| หุ่นคันแรก (ARIA-001) | [`ARIA_001/`](ARIA_001/) → `Newassembly.f3z`, `Asembly2.f3z`, `Robot_*`, `part-scissor/`, `assembly_with_arm/`, `export_Newassembly/`, `simulation/`, `fusion_scripts/` | แบบของหุ่นที่สร้างและแข่งแล้ว ไม่ใช่รุ่นเก่าของ R7 |

**จัดโฟลเดอร์ 29 ธ.ค. 2026** (ย้ายที่อย่างเดียว ไม่ได้ลบหรือแก้ไฟล์แบบ)

- ไฟล์ของหุ่นคันแรกที่เคยวางอยู่ใน `05_CAD/` ตรงๆ → `05_CAD/ARIA_001/`
- โฟลเดอร์ R2, R4, R5 → `05_CAD/ARIA_R2-R5_old/` ชื่อโฟลเดอร์ข้างในเหมือนเดิม
- ภาพ `ARIA_R5_*.png` จาก `Claude outputs/` → `05_CAD/ARIA_R2-R5_old/ARIA_R5_renders/`
- พาธในสคริปต์และเอกสารแก้ตามแล้ว ยกเว้นไฟล์ผลลัพธ์ที่บันทึกพาธตอนรัน (`04_การวิเคราะห์โครงสร้าง/*.json`, `data/sources.csv`, `airpath-sections.json`) ที่ยังเป็นพาธเดิม
