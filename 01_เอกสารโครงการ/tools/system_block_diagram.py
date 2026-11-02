"""
system_block_diagram.py — สร้างแผนภาพบล็อกระบบ MRC-001 (SVG) แล้ว render PNG ด้วย Chrome headless

ที่มาของข้อมูลในผัง (แก้ผังเมื่อสิ่งเหล่านี้เปลี่ยน):
  ผังไฟ 4 buck ........ 08_การคำนวณ/23_งบพลังงาน_ผัง4buck.md §23.1 (C56)
  แบต/ฟิวส์/สวิตช์ ..... 08_การคำนวณ/14_ผังจ่ายไฟและขนาดสาย.md §14.1
  ขา/อุปกรณ์ ESP32 ..... src/pins.h
  จอ ST7735S .......... 08_การคำนวณ/10 C65 (GC9A01 เสีย 12 ต.ค.)
  Pi / คลาวด์ ARIA ..... 11_pi5_vision/src/ (mrc_web.py, sync_supabase.py, air_sensor.py)

ใช้:  python3 "01_เอกสารโครงการ/tools/system_block_diagram.py"
ผล:   media/proposal_assets/system_block_diagram.svg + .png
"""
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "media" / "proposal_assets"
W, H = 1800, 1310
FONT = "'IBM Plex Sans Thai','Sukhumvit Set','Thonburi',sans-serif"

# ── สี ────────────────────────────────────────────────────────────────
C = {
    "power": "#566573", "pi": "#1F3A93", "esp": "#0E7C7B", "io": "#7D3C98",
    "drv": "#2874A6", "act": "#BA4A00", "ext": "#2C3E50", "rsv": "#909497",
    "sig": "#1B2631", "fb": "#7D3C98",
    "v12": "#C0392B", "v6": "#D68910", "v5": "#239B56", "bat": "#212F3D",
    "ink": "#1C2833", "sub": "#566573",
}

out = []


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, color=None, weight=400, anchor="start", halo=False, italic=False):
    color = color or C["ink"]
    h = ' stroke="#fff" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    it = ' font-style="italic"' if italic else ""
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
               f'text-anchor="{anchor}"{h}{it}>{esc(s)}</text>')


def block(x, y, w, h, color, title, lines=(), sub=None, dashed=False, big=False):
    hh = 38 if big else 30
    ts = 17 if big else 14.5
    dash = ' stroke-dasharray="7 5"' if dashed else ""
    fill = "#FBFCFC" if dashed else "#FFFFFF"
    out.append(f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}"/></g>')
    if not dashed:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="8" fill="{color}"/>')
        out.append(f'<rect x="{x}" y="{y + hh - 8}" width="{w}" height="8" fill="{color}"/>')
        tcol = "#FFFFFF"
    else:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="8" fill="#EEF0F1"/>')
        out.append(f'<rect x="{x}" y="{y + hh - 8}" width="{w}" height="8" fill="#EEF0F1"/>')
        tcol = color
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{color}" stroke-width="1.6"{dash}/>')
    text(x + w / 2, y + hh / 2 + ts * 0.36, title, ts, tcol, 700, "middle")
    cy = y + hh + 21
    if sub:
        text(x + w / 2, cy, sub, 13, color, 600, "middle", italic=True)
        cy += 22
    for ln in lines:
        text(x + w / 2, cy, ln, 13, C["ink"] if not dashed else C["sub"], 400, "middle")
        cy += 20


def path(pts, color, width=2, dash=None, start=False, end=True):
    d = "M" + " L".join(f"{px},{py}" for px, py in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    key = color.lstrip("#")
    ms = f' marker-start="url(#a{key})"' if start else ""
    me = f' marker-end="url(#a{key})"' if end else ""
    out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
               f'stroke-linejoin="round"{da}{ms}{me}/>')


def dot(x, y, color, r=5):
    out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


def zone(x, y, w, h, label, lx=16):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#F4F6F8" stroke="#D5DBDF" stroke-width="1"/>')
    text(x + lx, y + 24, label, 13.5, "#5D6D7E", 700)


# ── defs ─────────────────────────────────────────────────────────────
defs = ['<filter id="sh" x="-5%" y="-5%" width="110%" height="120%">'
        '<feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#1B2631" flood-opacity="0.13"/></filter>']
for col in {C[k] for k in ("sig", "fb", "v12", "v6", "v5", "bat", "rsv")}:
    k = col.lstrip("#")
    defs.append(f'<marker id="a{k}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')

# ── หัวกระดาษ ─────────────────────────────────────────────────────────
out.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
out.append(f'<rect x="0" y="0" width="{W}" height="6" fill="{C["pi"]}"/>')
text(40, 56, "แผนภาพบล็อกระบบ หุ่นยนต์ MRC-001", 30, C["pi"], 700)
text(40, 88, "System Block Diagram — หุ่นยนต์อเนกประสงค์สำหรับสนามแข่ง: เก็บขยะ และอ่านมิเตอร์น้ำ/ไฟฟ้าด้วยกล้อง", 16, C["sub"], 500)
out.append(f'<rect x="1436" y="30" width="340" height="66" rx="6" fill="#F4F6F8" stroke="#D5DBDF"/>')
text(1452, 56, "ปรับปรุงล่าสุด 14 ต.ค. 2026", 13.5, C["ink"], 700)
text(1452, 80, "อ้างอิง: src/pins.h · ไฟล์ 08/14, 08/23 · C56, C65", 12.5, C["sub"])
out.append(f'<line x1="24" y1="112" x2="{W - 24}" y2="112" stroke="#D5DBDF" stroke-width="1.2"/>')

# ── โซน ──────────────────────────────────────────────────────────────
zone(24, 128, 400, 1062, "① ระบบไฟฟ้ากำลัง · POWER")
zone(444, 128, 1332, 140, "⓪ ผู้ใช้งานและคลาวด์ · USER & CLOUD")
zone(444, 284, 1332, 486, "② ประมวลผลและสื่อสาร · CONTROL")
zone(444, 786, 1332, 404, "③ ขับเคลื่อนและกลไก · ACTUATION", lx=42)

# ═════ ① ไฟฟ้ากำลัง ═════
block(64, 168, 320, 62, C["power"], "เครื่องชาร์จบาลานซ์ (ภายนอก)", ["ชาร์จไม่เกิน 1C = 2.2 A"], dashed=True)
path([(224, 230), (224, 262)], C["rsv"], 2, dash="6 4")
block(64, 262, 320, 104, C["power"], "แบตเตอรี่ LiPo 4S1P",
      ["GNB 2200 mAh · 100C · 32.56 Wh", "14.8 V (เต็ม 16.8 V · ตัด 14.0 V)", "ไม่มี BMS"])
path([(139, 366), (139, 404)], C["bat"], 3.2)
path([(309, 366), (309, 404)], C["bat"], 1.6)
text(316, 390, "สายบาลานซ์", 11.5, C["sub"], halo=True)
block(64, 404, 150, 62, C["power"], "ฟิวส์ 15 A", ["ชิดขั้วบวกแพ็ค"])
block(234, 404, 150, 62, C["power"], "บัซเซอร์ LiPo", ["เตือน 3.5 V/เซลล์"])
path([(139, 466), (139, 490)], C["bat"], 3.2)
block(64, 490, 150, 62, C["power"], "สวิตช์หลัก", ["R_on < 5 mΩ"])
text(309, 512, "กราวด์ทั้งหมดรวม", 12, C["sub"], anchor="middle")
text(309, 530, "ที่ star ground จุดเดียว", 12, C["sub"], anchor="middle")
path([(139, 552), (139, 588)], C["bat"], 3.2, end=False)
dot(139, 588, C["bat"], 6)
text(152, 593, "จุดกระจายไฟ (star point)", 12, C["sub"], halo=True)
path([(139, 588), (84, 588), (84, 913)], C["bat"], 3.2, end=False)
bucks = [  # y, ชื่อ, ปลายทาง
    (620, "Buck 5 V (1) · 5 A", "→ Pi 5 + กล้อง + เซนเซอร์อากาศ"),
    (706, "Buck 5 V (2) · 5 A", "→ ESP32-S3 + จอ TFT"),
    (792, "Buck 12 V · 8 A", "→ DRV8871 ×2 + Blower"),
    (878, "Buck 6 V · 5 A", "→ MG996R ×2 + มอเตอร์แปรง"),
]
for by, name, dest in bucks:
    path([(84, by + 35), (110, by + 35)], C["bat"], 2.4)
    block(110, by, 274, 70, C["power"], name, [dest])
dot(84, 655, C["bat"], 3.5); dot(84, 741, C["bat"], 3.5); dot(84, 827, C["bat"], 3.5)

# ═════ ⓪ ผู้ใช้งานและคลาวด์ ═════
block(700, 160, 360, 90, C["ext"], "ผู้ควบคุม · เว็บห้องขับ /drive",
      ["เบราว์เซอร์บนโทรศัพท์ / โน้ตบุ๊ก", "จอยสติ๊ก · ปุ่ม E-STOP · ภาพสด"])
block(1250, 160, 490, 90, C["ext"], "คลาวด์ ARIA (Supabase + Netlify)",
      ["Edge Function ingest · ฐานข้อมูลค่ามิเตอร์", "เว็บ ARIA สำหรับผู้ดูแลหอพัก"])

# ═════ ② ประมวลผล ═════
block(700, 316, 440, 166, C["pi"], "Raspberry Pi 5  ·  Ubuntu", big=True,
      sub="หน่วยประมวลผลระดับสูง",
      lines=["เว็บเซิร์ฟเวอร์ห้องขับ + สตรีมภาพ MJPEG",
             "อ่านค่ามิเตอร์จากภาพ (YOLO + OCR)",
             "บันทึกผล + ซิงก์ขึ้นคลาวด์ ARIA"])
block(700, 560, 440, 170, C["esp"], "ESP32-S3 N16R8  ·  DevKitC-1", big=True,
      sub="ตัวควบคุมเรียลไทม์ · เจ้าของความปลอดภัย",
      lines=["ขับมอเตอร์ PWM (LEDC) + นับ encoder (PCNT)",
             "คุมดูด / แปรง / เซอร์โวเสาและมุมกล้อง",
             "Interlock · E-STOP (พับเสาก่อนปล่อย) · watchdog"])

# Pi ↔ ผู้ควบคุม / คลาวด์
path([(880, 250), (880, 316)], C["sig"], 2, start=True)
text(868, 278, "Wi-Fi · WebSocket (คำสั่ง / telemetry) + ภาพ MJPEG", 12.5, C["sig"], 600, "end", halo=True)
path([(1100, 316), (1100, 205), (1250, 205)], C["sig"], 2, start=True)
text(1112, 196, "HTTPS", 12.5, C["sig"], 700, halo=True)
text(1112, 228, "ส่งผลอ่าน + รูป ↑", 12, C["sub"], halo=True)
text(1112, 246, "ดึงทะเบียนห้อง ↓", 12, C["sub"], halo=True)

# Pi ↔ ESP32
path([(860, 482), (860, 560)], C["sig"], 2.6, start=True)
text(872, 512, "UART0 · 115200 bps", 13, C["sig"], 700, halo=True)
text(872, 532, "คำสั่ง $… / telemetry #… + heartbeat", 12, C["sub"], halo=True)
path([(1080, 482), (1080, 560)], C["rsv"], 1.6, dash="6 4")
text(1092, 518, "USB-C (แฟลช / คอนโซล)", 12, C["sub"], halo=True)

# อุปกรณ์รอบ Pi
block(1250, 316, 490, 70, C["io"], "กล้อง Logitech BRIO 4K", ["ภาพสดสำหรับขับ + ภาพอ่านมิเตอร์"])
path([(1250, 351), (1140, 351)], C["sig"], 2)
text(1195, 343, "USB", 12, C["sig"], 700, "middle", halo=True)
block(1250, 404, 490, 70, C["io"], "เซนเซอร์อากาศ ENS160 + AHT21", ["I²C · 0x53 / 0x38 · ไฟ 3.3 V"])
path([(1250, 439), (1140, 439)], C["sig"], 2)
text(1195, 431, "I²C-1", 12, C["sig"], 700, "middle", halo=True)

# อุปกรณ์รอบ ESP32
block(1250, 560, 490, 70, C["io"], "จอสถานะ TFT 1.8\" ST7735S", ["SPI 20 MHz · 160×128 แนวนอน"])
path([(1140, 595), (1250, 595)], C["sig"], 2)
text(1195, 587, "SPI", 12, C["sig"], 700, "middle", halo=True)
block(1250, 650, 490, 70, C["rsv"], "วัดแรงดันแบต / กระแสเซอร์โว", ["ADC1 · จองขาไว้ ยังไม่มีโค้ด"], dashed=True)
path([(1250, 685), (1140, 685)], C["rsv"], 1.6, dash="6 4")
text(1195, 677, "ADC1", 12, C["sub"], 700, "middle", halo=True)

# ไฟเลี้ยงสมอง
path([(384, 655), (560, 655), (560, 396), (700, 396)], C["v5"], 2.6)
text(570, 388, "5 V (1)", 12, C["v5"], 700, halo=True)
path([(384, 741), (600, 741), (600, 645), (700, 645)], C["v5"], 2.6)
text(610, 637, "5 V (2)", 12, C["v5"], 700, halo=True)

# ═════ ③ ขับเคลื่อน ═════
cols = [490, 742, 994, 1246, 1498]
cw = 232
cx = [c + cw / 2 for c in cols]
DRV_Y, LOAD_Y = 868, 1000

path([(920, 730), (920, 826)], C["sig"], 2.6, end=False)
dot(920, 826, C["sig"], 4)
out.append(f'<line x1="{cx[0]}" y1="826" x2="{cx[4]}" y2="826" stroke="{C["sig"]}" stroke-width="2.6"/>')
sig_lbl = ["PWM 20 kHz ×4", "GPIO เปิด/ปิด", "PWM 20 kHz", "PWM 50 Hz", "PWM 50 Hz"]
for i, x in enumerate(cx):
    end_y = DRV_Y if i < 3 else LOAD_Y
    path([(x, 826), (x, end_y)], C["sig"], 2)
    text(x + 8, 852, sig_lbl[i], 12, C["sig"], 600, halo=True)

block(cols[0], DRV_Y, cw, 90, C["drv"], "DRV8871 ×2", ["H-bridge มอเตอร์ล้อ", "จำกัดกระแส ~2.5 A/ตัว"])
block(cols[1], DRV_Y, cw, 90, C["drv"], "MOSFET IRLZ44N", ["สวิตช์ฝั่งกราวด์", "+ ไดโอด SS34"])
block(cols[2], DRV_Y, cw, 90, C["drv"], "MOSFET IRLZ44N", ["สวิตช์ฝั่งกราวด์", "+ ไดโอด SS34"])
for i in (3, 4):
    out.append(f'<rect x="{cols[i] + 30}" y="{DRV_Y + 50}" width="{cw - 60}" height="26" rx="13" fill="#FFFFFF" stroke="#D5DBDF"/>')
    text(cx[i], DRV_Y + 68, "ต่อตรง + pull-down 10 kΩ", 11.5, C["sub"], anchor="middle")
for i in range(3):
    path([(cx[i], DRV_Y + 90), (cx[i], LOAD_Y)], C["sig"], 2)

block(cols[0], LOAD_Y, cw, 100, C["act"], "มอเตอร์ขับ JGB37-520 ×2", ["12 V · 178 rpm · ทด 56:1", "Hall encoder ล้อซ้าย/ขวา"])
block(cols[1], LOAD_Y, cw, 100, C["act"], "Blower AVC BA10033B12U", ["พัดลมดูด 12 V", "พิกัด 1.55 A"])
block(cols[2], LOAD_Y, cw, 100, C["act"], "แปรงปัด JGB37-520", ["6 V · ~200 rpm", "ปัดขยะเข้าปากดูด"])
block(cols[3], LOAD_Y, cw, 100, C["act"], "เซอร์โว MG996R · เสา", ["6 V · ขับ scissor", "ยก-ลดกล้อง"])
block(cols[4], LOAD_Y, cw, 100, C["act"], "เซอร์โว MG996R · กล้อง", ["6 V · ปรับมุม", "ก้ม-เงยกล้อง"])

# encoder ป้อนกลับ
path([(cols[0], 1050), (470, 1050), (470, 778), (740, 778), (740, 730)], C["fb"], 2, dash="7 4")
text(484, 772, "encoder A/B → PCNT (ป้อนกลับความเร็ว)", 12, C["fb"], 600, halo=True)

# รางไฟ 12 V / 6 V
path([(384, 827), (400, 827), (400, 1140), (cx[1], 1140)], C["v12"], 2.8, end=False)
path([(732, 1140), (732, 913), (cols[0] + cw, 913)], C["v12"], 2.6)
path([(cx[1], 1140), (cx[1], LOAD_Y + 100)], C["v12"], 2.6)
dot(732, 1140, C["v12"], 4)
text(414, 1132, "ราง 12 V · มอเตอร์ขับ + ดูด", 12.5, C["v12"], 700, halo=True)
path([(250, 948), (250, 1160), (cx[4], 1160)], C["v6"], 2.8, end=False)
for i in (2, 3, 4):
    path([(cx[i], 1160), (cx[i], LOAD_Y + 100)], C["v6"], 2.6)
    if i < 4:
        dot(cx[i], 1160, C["v6"], 4)
text(880, 1180, "ราง 6 V · เซอร์โว ×2 + แปรง", 12.5, C["v6"], 700, halo=True)

# ═════ คำอธิบายสัญลักษณ์ + หมายเหตุ ═════
ly = 1226
legend = [
    ("sig", None, 2.4, "สัญญาณควบคุม / ข้อมูล"),
    ("fb", "7 4", 2, "สัญญาณป้อนกลับ"),
    ("bat", None, 3.2, "ไฟแบต (ก่อนแปลง)"),
    ("v12", None, 2.8, "ไฟ 12 V"),
    ("v6", None, 2.8, "ไฟ 6 V"),
    ("v5", None, 2.8, "ไฟ 5 V"),
    ("rsv", "6 4", 1.6, "ภายนอก / จองไว้"),
]
lx = 40
for key, dash, wdt, lab in legend:
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 40}" y2="{ly}" stroke="{C[key]}" stroke-width="{wdt}"{da}/>')
    text(lx + 50, ly + 4.5, lab, 13, C["ink"])
    lx += 70 + len(lab) * 7.6
text(40, 1262, "หมายเหตุ: พิกัดกระแส/แรงดันในผังมาจากสเปกและการคำนวณ ยังไม่ได้วัดกระแสจริงบนหุ่น · ตัด HC-SR04 ออกแล้ว (C26) · "
     "จอกลม GC9A01 เสีย เปลี่ยนเป็น ST7735S (C65)", 12.5, C["sub"])
text(40, 1284, "ผังไฟ 4 buck ตามไฟล์ 23 (C56: buck 5 V (1) ของ Pi พีค 5.52 A > 5 A ยังค้าง) · "
     "ESP32 ได้ไฟ 5 V สองทาง (buck + USB จาก Pi) ยังไม่ยืนยันไดโอดกันย้อน (C65)", 12.5, C["sub"])

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="{FONT}"><defs>{"".join(defs)}</defs>{"".join(out)}</svg>')

OUT.mkdir(parents=True, exist_ok=True)
svg_path = OUT / "system_block_diagram.svg"
png_path = OUT / "system_block_diagram.png"
svg_path.write_text(svg, encoding="utf-8")

html = ('<!doctype html><html><head><meta charset="utf-8">'
        '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&display=block" rel="stylesheet">'
        f'<style>html,body{{margin:0;background:#fff}}</style></head><body>{svg}</body></html>')
with tempfile.TemporaryDirectory() as td:
    hp = pathlib.Path(td) / "d.html"
    hp.write_text(html, encoding="utf-8")
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new",
                    "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={W},{H}", "--virtual-time-budget=8000",
                    f"--screenshot={png_path}", hp.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(svg_path, png_path, sep="\n")
