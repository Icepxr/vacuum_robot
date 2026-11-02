"""อ่านมิเตอร์จากไฟล์รูปที่ถ่ายเก็บไว้ (ไม่ใช่ real-time)

    python read_image.py photo.jpg                  # รูปเดียว
    python read_image.py a.jpg b.jpg c.jpg --vote   # หลายรูปของมิเตอร์ตัวเดียวกัน -> โหวตรวมเป็นคำตอบเดียว
    python read_image.py photos/*.jpg               # หลายรูป อ่านแยกทีละรูป
    python read_image.py photo.jpg --save out/      # เซฟภาพที่วาดกรอบ + แถบที่ดัดตรงแล้ว
"""
import argparse
from pathlib import Path
import cv2
from meter_reader import MeterReader

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("images", nargs="+")
ap.add_argument("--vote", action="store_true", help="ทุกรูปเป็นมิเตอร์ตัวเดียวกัน โหวตเป็นคำตอบเดียว")
ap.add_argument("--digit", default=str(HERE / "weights/digit.pt"))
ap.add_argument("--easyocr-dir", default=str(HERE / "weights/easyocr"))
ap.add_argument("--no-easyocr", action="store_true")
ap.add_argument("--save", default=None, help="โฟลเดอร์เซฟภาพผล")
a = ap.parse_args()

ocr_dir = a.easyocr_dir if Path(a.easyocr_dir).exists() else None
reader = MeterReader(a.digit, easyocr_dir=ocr_dir, use_easyocr=not a.no_easyocr)
save = Path(a.save) if a.save else None
if save:
    save.mkdir(parents=True, exist_ok=True)

frames = []
for p in a.images:
    img = cv2.imread(p)                      # cv2.imread ได้ BGR อยู่แล้ว
    if img is None:
        print(f"{p}: เปิดไม่ได้")
        continue
    frames.append(img)
    if a.vote:
        continue
    res = reader.read(img)
    if res is None:
        print(f"{p}: อ่านไม่ได้ ({reader.last_fail})")
    else:
        warn = "" if res.conf >= 1.0 else "   <- EasyOCR กับ YOLO ไม่ตรงกัน แนะนำถ่ายซ้ำ"
        print(f"{p}: {res.meter} {res.text} (conf {res.conf:.2f}, {res.source}){warn}")
    if save:
        stem = Path(p).stem
        cv2.imwrite(str(save / f"{stem}_result.jpg"), reader.draw(img, res))
        if res is not None:
            cv2.imwrite(str(save / f"{stem}_strip.jpg"), res.crop)

if a.vote and frames:
    res, votes = reader.read_stable(frames, min_votes=min(3, len(frames)))
    if res is None:
        print(f"อ่านไม่ได้ — โหวตที่ได้: {votes}")
    else:
        print(f"{res.meter} {res.text} (ตรงกัน {res.conf:.0%} จาก {len(votes)} รูป) โหวต: {votes}")
