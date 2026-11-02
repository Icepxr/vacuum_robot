# สร้าง Figure 13.1 (ภาพต้นฉบับ → กรอบ+มุมแถบ → แถบหลังดัด → กรอบตัวเลข YOLO)
# ใช้: cd "text reader" && python make_pipeline_figure.py "elec/image.png" "water/image.png" out.png
import sys, cv2, numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from meter_reader import MeterReader, normalize_strip
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = MeterReader(str(__import__("pathlib").Path(__file__).resolve().parent / "weights/digit.pt"), use_easyocr=False)
B = str(__import__("pathlib").Path(__file__).resolve().parent.parent / "Meter_picture") + "/"
picks = [("Electricity meter", B+sys.argv[1]), ("Water meter", B+sys.argv[2])]
rgb = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2RGB)
def label(im, text, org, col, scale, th):
    (w, h), bl = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, th)
    x, y = org
    cv2.rectangle(im, (x, y - h - bl - 6), (x + w + 10, y + 2), col, -1)
    cv2.putText(im, text, (x + 5, y - bl), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), th, cv2.LINE_AA)
fig = plt.figure(figsize=(16, 8.4))
gs = fig.add_gridspec(4, 3, width_ratios=[1.35, 1.0, 1.25], hspace=0.38, wspace=0.06)
for row, (name, p) in enumerate(picks):
    img = cv2.imread(p); H, W = img.shape[:2]
    strip, t = R.locate(img)
    x1, y1, x2, y2 = R.last_box
    ov = img.copy()
    cv2.rectangle(ov, (x1, y1), (x2, y2), (0, 170, 0), 3)
    cv2.polylines(ov, [R.last_quad.astype(np.int32)], True, (0, 215, 255), 3, cv2.LINE_AA)
    for q in R.last_quad.astype(int):
        cv2.circle(ov, tuple(q), 7, (0, 0, 230), -1)
    mx, my = int(0.25 * (x2 - x1)), int(0.25 * (y2 - y1))
    cx1, cy1, cx2, cy2 = max(0, x1 - mx), max(0, y1 - my - 40), min(W, x2 + mx), min(H, y2 + my)
    ov = ov[cy1:cy2, cx1:cx2].copy()
    fs = ov.shape[1] / 520; label(ov, f"meter type: {t}", (x1 - cx1, max(int(40*fs), y1 - cy1 - 8)), (0, 150, 0), 0.8*fs, max(2, int(2*fs)))
    norm = normalize_strip(strip)
    d = R.digit(norm, conf=0.05, classes=R.digit_classes, agnostic_nms=True, verbose=False)[0]
    keep = d.boxes.conf.argsort(descending=True)[:4]
    keep = keep[d.boxes.xyxy[keep, 0].argsort()]
    S = 4; det = cv2.resize(strip, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    fs2 = det.shape[1] / 1100; pad = int(70*fs2); det = cv2.copyMakeBorder(det, pad, 0, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    txt, confs = "", []
    for j in keep:
        bx = (d.boxes.xyxy[j].numpy() * S).astype(int); bx[[1, 3]] += pad
        c = float(d.boxes.conf[j]); k = d.names[int(d.boxes.cls[j])]
        txt += str(k); confs.append(c)
        cv2.rectangle(det, tuple(bx[:2]), tuple(bx[2:]), (200, 0, 200), max(4, int(4*fs2)))
        label(det, f"{k}  {c:.2f}", (bx[0], bx[1] - 4), (200, 0, 200), 1.3*fs2, max(2, int(3*fs2)))
    ax = [fig.add_subplot(gs[2*row:2*row+2, 0]), fig.add_subplot(gs[2*row:2*row+2, 1]),
          fig.add_subplot(gs[2*row, 2]), fig.add_subplot(gs[2*row+1, 2])]
    panels = [(rgb(img), "(a) Original image"),
              (rgb(ov), "(b) Detected meter body (green) and strip corners (yellow)"),
              (rgb(strip), f"(c) Perspective-corrected strip ({strip.shape[1]}×{strip.shape[0]} px)"),
              (rgb(det), f"(d) YOLO digit detections → {txt}  (mean conf {np.mean(confs):.2f})")]
    for a, (im, title) in zip(ax, panels):
        a.imshow(im); a.set_xticks([]); a.set_yticks([]); a.set_title(title, fontsize=10.5)
    ax[0].set_ylabel(name, fontsize=13, fontweight="bold")
    print(name, txt, np.mean(confs))
plt.savefig(sys.argv[3], dpi=170, bbox_inches="tight", facecolor="white")
