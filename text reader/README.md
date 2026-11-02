# meter_reader — อ่านมิเตอร์จำลองจากภาพ (OpenCV + EasyOCR + YOLO)

ส่งภาพเข้า ได้ **ประเภทมิเตอร์ (water/elec) + เลข 4 หลัก** กลับไป ไม่มีโค้ดเปิดกล้อง ใช้กล้องของตัวเองได้เลย

```
meter-reader-share/
├── meter_reader.py          ← โค้ดทั้งหมดอยู่ไฟล์นี้ไฟล์เดียว
├── requirements.txt
└── weights/
    ├── digit.pt             ← YOLO อ่านเลข 0-9 (weight1)
    └── easyocr/             ← craft_mlt_25k.pth + english_g2.pth (ให้รัน offline ได้)
```

## ติดตั้ง

```bash
pip install -r requirements.txt
```

ใช้ venv ใหม่: EasyOCR จะลง numpy 2.x ซึ่งพังกับ torch รุ่นเก่า

## ใช้งาน

```python
import cv2
from meter_reader import MeterReader

# สร้างครั้งเดียวตอนเริ่มโปรแกรม (โหลดโมเดลหลายวินาที) — อย่าสร้างใหม่ทุกครั้งที่อ่าน
reader = MeterReader("weights/digit.pt", easyocr_dir="weights/easyocr")

# แบบแนะนำ: ถ่ายหลายเฟรม (3-7) แล้วโหวต
frames = [...]                               # ภาพจากกล้อง แบบ BGR (ของ OpenCV)
res, votes = reader.read_stable(frames)
if res is None:
    print("อ่านไม่ได้ ถ่ายซ้ำ", votes)
else:
    print(res.meter, res.text, res.conf)     # "water" "8785" 1.0
    cv2.imwrite("strip.jpg", res.crop)       # แถบที่ดัดตรงแล้ว ไว้แสดง/เก็บหลักฐาน

# ภาพเดียว
res = reader.read(frame)                     # None -> ดูสาเหตุที่ reader.last_fail
preview = reader.draw(frame, res)            # วาดกรอบกล่อง/แถบลงภาพ (ไม่บังคับ)
```

**ผลที่ได้ (`Reading`)**
| field | ความหมาย |
|---|---|
| `meter` | `"water"` (ทรงกลม) หรือ `"elec"` (ทรงเหลี่ยม) |
| `text` | เลขที่อ่านได้ |
| `conf` | `read`: 1.0 = EasyOCR กับ YOLO อ่านตรงกัน, ต่ำกว่า = ไม่ตรงกัน (แนะนำถ่ายซ้ำ) / `read_stable`: สัดส่วนเฟรมที่อ่านตรงกับผลโหวต |
| `meter_conf` | ความชัดของการแยกประเภท |
| `crop` | ภาพแถบตัวเลขที่ดัดตรงแล้ว |

## อ่านจากรูปที่ถ่ายเก็บไว้ (ไม่ real-time)

```bash
python read_image.py photo.jpg                     # รูปเดียว
python read_image.py a.jpg b.jpg c.jpg --vote      # หลายรูปของมิเตอร์ตัวเดียวกัน -> คำตอบเดียว
python read_image.py photo.jpg --save out/         # เซฟภาพวาดกรอบ + แถบที่ดัดตรง
```

ในโค้ด:
```python
img = cv2.imread("photo.jpg")                                   # จากไฟล์ (BGR อยู่แล้ว)
img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)   # จาก bytes ที่อัปโหลดมา
res = reader.read(img)
```

## ⚠️ สีของภาพต้องเป็น BGR
โค้ดแยกกล่องด้วยสี ถ้าส่งภาพ RGB มา สีจะสลับแล้วหากล่องไม่เจอ
- `cv2.VideoCapture` → BGR อยู่แล้ว ใช้ได้เลย
- Picamera2 `format="RGB888"` → ได้ BGR ใน memory ใช้ได้เลย
- PIL / ภาพจากเว็บ / `format="BGR888"` ของ Picamera2 → แปลงก่อน `cv2.cvtColor(img, cv2.COLOR_RGB2BGR)`

## ตัวเลือก
- `use_easyocr=False` — YOLO อย่างเดียว เร็วกว่า ~4.5 เท่า (73 ms vs 342 ms/รูป บน Mac CPU)
  แม่นเท่ากันบนฟอนต์ปัจจุบัน แต่ถ้าวันแข่งเปลี่ยนฟอนต์จะไม่มี EasyOCR เป็นตัวสำรอง
- `reader.read(frame, meter="water")` — ถ้ารู้ประเภทอยู่แล้ว ข้ามการดูรูปทรง
- Raspberry Pi: แปลง `digit.pt` เป็น NCNN เร็วกว่า 2-3 เท่า แล้วส่งชื่อโฟลเดอร์แทน
  ```bash
  yolo export model=weights/digit.pt format=ncnn       # -> weights/digit_ncnn_model/
  ```
  ```python
  reader = MeterReader("weights/digit_ncnn_model", easyocr_dir="weights/easyocr")
  ```
  (ต้อง `pip install ncnn` และห้ามเปลี่ยนชื่อโฟลเดอร์ ต้องลงท้าย `_ncnn_model`)

## หลักการ
1. **หากล่องสีน้ำเงิน** — Lab: a > 131, b < 110
2. **แยกประเภท** — กล่องสี่เหลี่ยมเห็นเป็นหลายเหลี่ยม ≤ 6 มุมเสมอ ทรงกระบอกมีขอบโค้ง → วัดว่าเบี่ยงจาก 6 มุมแค่ไหน
3. **หาแถบ** — ส่วนที่ไม่ใช่สีกล่องและไม่ใช่สีส้ม/แดงในกล่อง รูปร่างยาว (ได้ทั้งแถบขาวและแถบฟ้า)
4. **ดัดภาพจาก 4 มุม** — แก้เอียง/เฉียง
5. **อ่าน** — EasyOCR + YOLO ตรวจกัน
6. **โหวตหลายเฟรม**

ผลบนรูปทดสอบ 74 รูป: แยกประเภทถูก 74/74, อ่านถูก 74/74

**ข้อจำกัด:** ค่าคงที่ (`BODY_A`, `BODY_B`, `WARM_A`, `SHAPE_THR`, `N_DIGITS` บนหัวไฟล์) ปรับจากรูปชุดนั้น
ถ้าเปลี่ยนสีกล่อง สีแถบ จำนวนหลัก หรือมีของสีน้ำเงินชิ้นใหญ่ในฉาก ต้องปรับค่าใหม่
