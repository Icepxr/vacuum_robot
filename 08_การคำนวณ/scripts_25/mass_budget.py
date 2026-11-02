"""ไฟล์ 25 §25.8 — งบมวลหุ่นทั้งคัน v2 (3 ต.ค. 2026 · รอบสาม): ชิ้นพิมพ์จาก slicer + ฮาร์ดแวร์จากสเปก/ร้านค้า
แหล่งเดียวของรายการมวล → robot_cog.py และเว็บแถบ "หุ่นทั้งคัน" (motion-simulator/js/robot.mjs) ใช้ค่าชุดนี้
ป้าย: [slicer] = ค่าประมาณของ slicer ยังไม่ชั่ง · [สเปก] = เอกสารผู้ผลิต/ร้าน · [ประมาณการ] · [สมมติ]
รัน: python3 mass_budget.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
cad = {g['key']: g for g in json.load(open(os.path.join(HERE, 'robot_parts.json')))}
C = lambda k: cad[k]['com_mm']

# ── ชิ้นพิมพ์ตัวถัง (PLA) — มวล slicer "Model Filament" ไม่รวม support · จับคู่ด้วยขนาดกรอบ CAD ──
PRINTED = [
    ('lower',    'ตัวถังล่าง (lower part · Neptune 4 Max 15 % cubic)',  493.81, C('lower'),    'slicer · ชื่อไฟล์'),
    ('upper',    'ชั้นบน (final_Robot2 · Qidi Q2)',                     286.58, C('upper'),    'slicer · ชื่อไฟล์'),
    ('topplate', 'แผ่นปิดบนครึ่งวงกลม (FF เพลต 2)',                      93.92, C('topplate'), 'slicer · กรอบ 150×260×10 พิมพ์ตั้งสูง 150 ✓'),
    ('lid',      'ฝา lid (FF เพลต 1)',                                   52.86, C('lid'),      'slicer · สูง 26 = กรอบ CAD ✓'),
    ('bin',      'ถังขยะ (FF เพลต 4)',                                   49.95, C('bin'),      'slicer · สูง 50 = กรอบ CAD ✓'),
    ('dustcan',  'dust can (FF เพลต 3)',                                 39.48, C('dustcan'),  'slicer · สูง 50 = กรอบ CAD ✓'),
    ('topcover', 'ฝาปิดด้านบน (FF เพลต 6 · PLA 30 %)',                 132.54, [145.0, 12.9, 145.0], 'slicer · ผู้ใช้ยืนยันชิ้น · ไม่มีใน Assam3 → ตำแหน่งสมมติ'),
    ('misc',     'ชิ้นเล็กขายึดมอเตอร์',                                 3.3,   C('misc'),     'CAD 5.43 cm³ × 1.23 × 0.5'),
]
# ── ฮาร์ดแวร์ ──
HARDWARE = [
    ('bat',    'แบต GNB 4S 2200 mAh',               231.0, [145.0, 73.0, 60.0],  'สเปกที่ซื้อ (system_architecture) · ตำแหน่งสมมติ'),
    ('motL',   'มอเตอร์ขับ JGB37-520 56:1 + encoder ซ้าย', 165.0, C('motL'), 'ร้านค้า 158–170 g'),
    ('motR',   'มอเตอร์ขับ JGB37-520 56:1 + encoder ขวา', 165.0, C('motR'), 'ร้านค้า 158–170 g'),
    ('brkL',   'ขายึดมอเตอร์ 37 mm ซ้าย',            20.0, C('motL'),       'ประมาณการ'),
    ('brkR',   'ขายึดมอเตอร์ 37 mm ขวา',             20.0, C('motR'),       'ประมาณการ'),
    ('wheelL', 'ล้อ Ø87 (ยาง+ดุม) ซ้าย',              70.0, C('tyreL'),      'ประมาณการ · ต้องชั่ง'),
    ('wheelR', 'ล้อ Ø87 (ยาง+ดุม) ขวา',               70.0, C('tyreR'),      'ประมาณการ · ต้องชั่ง'),
    ('casterA','ล้อหมุนอิสระ 1',                       20.0, 'caster',        'ประมาณการ · C59'),
    ('casterB','ล้อหมุนอิสระ 2',                       20.0, 'caster2',       'ประมาณการ · C59 (0 ถ้ามีตัวเดียว)'),
    ('blower', 'Blower AVC BA10033B12U',              180.0, [0.0, 13.0, 118.0], 'เฟรม 97×97×33 เท่า Delta BFB1012 = 180 g (Digi-Key) · system_architecture 180 g'),
    ('bmotor', 'มอเตอร์แปรง JGB37-520 6 V 200 rpm',  150.0, [242.0, 108.0, 40.0], 'ร้านค้า 144–164 g ตามอัตราทด'),
    ('roller', 'แปรงลูกกลิ้ง',                         40.0, [243.0, -15.0, 47.0], 'ประมาณการ'),
    ('pi',     'Raspberry Pi 5 + Active Cooler',       80.0, [145.0, 73.0, 110.0], 'ร้านค้า บอร์ด 46–62 + cooler 29–50 g'),
    ('esp',    'ESP32-S3 + จอ GC9A01',                 25.0, [237.8, 12.9, 112.0], 'system_architecture ~10 + 15 g'),
    ('ens',    'ENS160 + AHT21',                         3.0, [145.0, 73.0, 120.0], 'ประมาณการ'),
    ('buck',   'Buck ×4 + DRV8871 ×3',                 115.0, [237.0, 60.0, 60.0],  'ประมาณการ 25 g/buck + 5 g/บอร์ด · รุ่นยังไม่ระบุ'),
    ('wire',   'สายไฟ ขั้วต่อ XT60 ฟิวส์ สวิตช์',       100.0, [110.0, 13.0, 80.0],  'ประมาณการ'),
    ('screw',  'สกรู น็อต แทรกเกลียว (ทั้งคัน)',        80.0, [130.0, 13.0, 80.0],  'ประมาณการ'),
]
# ── แขน (PETG standard · ผู้ใช้ยืนยัน 3 ต.ค.) — ใช้ใน arm_scissor.py ──
ARM_PRINTED_SLICER = 127.74 + 49.82 + 35.41 + 35.42 + 51.08 + 91.12     # เพลต 5, 7, 8, 9, 10, 11 = 390.59 g [slicer]
ARM_PRINTED_CAD_SOLID_PETG = (233.5 - 55.0) + 38.5 + 200.9              # กลไก (ไม่รวมเซอร์โว) + ฐาน + ชุดบน = 417.9 g [CAD × 1.27]
ARM_INFILL = ARM_PRINTED_SLICER / ARM_PRINTED_CAD_SOLID_PETG             # 0.935 — สัดส่วนเนื้อเฉลี่ย (แขนเฟือง 4 ตัว 30 % ตั้งใจลดน้ำหนัก)
M_BRIO = 63.0          # g [สเปก Logitech · ไม่รวมคลิป 44 g]
M_SERVO = 55.0         # g [datasheet MG996R]
M_TOP = 200.9 * ARM_INFILL + M_BRIO + M_SERVO   # ชุดบน = ชิ้นพิมพ์ + BRIO + MG996R แกนกล้อง X = 305.8 g [คำนวณ]

if __name__ == '__main__':
    sp = sum(m for _, _, m, _, _ in PRINTED); sh = sum(m for _, _, m, _, _ in HARDWARE)
    arm = (233.5 - 55.0) * ARM_INFILL + M_SERVO + 38.5 * ARM_INFILL + M_TOP
    print(f"ชิ้นพิมพ์ตัวถัง {sp:.1f} g · ฮาร์ดแวร์ {sh:.1f} g · แขน {arm:.1f} g (infill {ARM_INFILL:.3f} · ชุดบน {M_TOP:.1f})")
    print(f"รวม {sp + sh + arm:.1f} g")
