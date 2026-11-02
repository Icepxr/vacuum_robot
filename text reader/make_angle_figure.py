# สร้าง Figure 13.2 — ชุดมุมใหม่ 6 รูป พร้อมผลอ่านและค่าความมั่นใจ
# ใช้: cd "text reader" && python make_angle_figure.py <โฟลเดอร์ที่มี 6 รูปจาก ~/mrc/data/images ของ Pi> out.png
# เส้นกรอบ/มุมแถบ/กรอบตัวเลข คำนวณใหม่ด้วยโค้ดเดียวกับ tr (meter_reader.py + digit.pt)
# ส่วนตัวเลขผลอ่านและ conf ในป้าย = ค่าที่ engine tr บน Pi 5 บันทึกไว้ (รายงานการทดลองโมเดลอ่านมิเตอร์ 15 ต.ค. §6)
import sys
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from meter_reader import MeterReader, normalize_strip
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SET = [  # ไฟล์, เฉลย, มุม, conf จาก Pi
    ("20261015_081612_04d6094da9fc.jpg", "elec",  "9642", "slightly oblique",          0.91),
    ("20261015_081621_46ebd0cf9b5f.jpg", "elec",  "2184", "oblique + tilted strip",    0.88),
    ("20261015_081635_0e38ab99d8b6.jpg", "elec",  "6527", "steep side view",           0.90),
    ("20261015_081721_0e6e7a13b3de.jpg", "water", "5050", "low angle, far",            0.65),
    ("20261015_081748_f434063b621a.jpg", "water", "7133", "low angle, far, oblique",   0.69),
    ("20261015_081809_cfceb8bb18a4.jpg", "water", "6834", "low angle, oblique",        0.83),
]
src, out = Path(sys.argv[1]), sys.argv[2]
R = MeterReader(HERE / "weights/digit.pt", use_easyocr=False)
rgb = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2RGB)

def tag(im, text, org, col, s, th):
    (w, h), bl = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, s, th)
    x, y = org
    cv2.rectangle(im, (x, y - h - bl - 6), (x + w + 10, y + 2), col, -1)
    cv2.putText(im, text, (x + 5, y - bl), cv2.FONT_HERSHEY_SIMPLEX, s, (255, 255, 255), th, cv2.LINE_AA)

fig = plt.figure(figsize=(16, 9.6))
gs = fig.add_gridspec(4, 3, height_ratios=[3, 0.75, 3, 0.75], hspace=0.06, wspace=0.05)
for i, (fn, gt_t, gt_d, angle, pi_conf) in enumerate(SET):
    img = cv2.imread(str(src / fn))
    if img is None:
        sys.exit(f"ไม่พบ {src / fn}")
    H, W = img.shape[:2]
    res = R.read(img)
    ov = img.copy()
    lw = max(2, W // 400)
    if R.last_box:
        x1, y1, x2, y2 = R.last_box
        cv2.rectangle(ov, (x1, y1), (x2, y2), (0, 170, 0), lw)
    if R.last_quad is not None:
        cv2.polylines(ov, [R.last_quad.astype(np.int32)], True, (0, 215, 255), lw, cv2.LINE_AA)
    text = res.text if res else "—"
    ok = res is not None and text == gt_d and res.meter == gt_t
    s = W / 1280
    tag(ov, f"{gt_t}: {text}  conf {pi_conf:.2f}", (int(18 * s), int(58 * s)),
        (0, 150, 0) if ok else (0, 0, 200), 1.3 * s, max(2, int(3 * s)))
    r, c = divmod(i, 3)
    a = fig.add_subplot(gs[2 * r, c]); a.imshow(rgb(ov)); a.set_xticks([]); a.set_yticks([])
    a.set_title(f"({chr(97 + i)}) {'Electricity' if gt_t == 'elec' else 'Water'} {gt_d} — {angle}", fontsize=11)
    b = fig.add_subplot(gs[2 * r + 1, c]); b.set_xticks([]); b.set_yticks([])
    if res is not None:
        st = res.crop
        d = R.digit(normalize_strip(st), conf=0.05, classes=R.digit_classes, agnostic_nms=True, verbose=False)[0]
        k = d.boxes.conf.argsort(descending=True)[:4]
        k = k[d.boxes.xyxy[k, 0].argsort()]
        S = 3; det = cv2.resize(st, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
        for j in k:
            bx = (d.boxes.xyxy[j].numpy() * S).astype(int)
            cv2.rectangle(det, tuple(bx[:2]), tuple(bx[2:]), (200, 0, 200), 4)
        b.imshow(rgb(det))
    print(fn, gt_d, text, "OK" if ok else "MISMATCH")
fig.text(0.5, 0.075, "Green box = detected meter body · yellow = strip corners · magenta = YOLO digit boxes on the "
         "perspective-corrected strip · confidence = mean of 4 digit scores from the tr engine on Raspberry Pi 5",
         ha="center", fontsize=10, color="#444")
plt.savefig(out, dpi=160, bbox_inches="tight", facecolor="white")
print("saved", out)
