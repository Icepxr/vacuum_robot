"""Pi จำลองบนเครื่องตัวเอง: เซิร์ฟเวอร์หน้าขับตัวจริง (mrc_web) + กล้องปลอม + ESP32 ปลอม
รันผ่าน sim_pi.sh · ข้อมูลอยู่ใน 11_pi5_vision/data/sim (ไม่ปนของจริง) · ไม่ต่อคลาวด์ เปิดได้เฉพาะเครื่องนี้
จำลองแค่การรับส่งคำสั่ง ไม่ใช่ฟิสิกส์: ภาพนิ่งรูปเดียว ค่าที่อ่านกำหนดไว้ เสาถึงตำแหน่งทันที"""
import functools
import http.server
import os
import pty
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "11_pi5_vision/data/sim"
PHOTO, VALUE, KIND = ROOT / "Meter_picture/angle_set/20261015_081612_04d6094da9fc.jpg", 9642, "elec"
PI_PORT, WEB_PORT = 8000, 8766

# ต้องตั้งก่อน import: แยกโฟลเดอร์ข้อมูล และตัดทางไปคลาวด์
os.environ["MRC_DATA_DIR"] = str(DATA)
os.environ["ARIA_INGEST_URL"] = "http://127.0.0.1:9"
os.environ["ARIA_DEVICE_TOKEN_FILE"] = str(DATA / "no_token")
os.environ.pop("ARIA_DEVICE_TOKEN", None)
(DATA / "images").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "11_pi5_vision/src"))

import uvicorn                     # noqa: E402
import aria_store as S             # noqa: E402
import mrc_protocol as P           # noqa: E402
import mrc_web as W                # noqa: E402


class SimCamera:
    """รูปมิเตอร์รูปเดียว · กดถ่ายแล้วได้แถวรอตัดสินเหมือนกล้องจริง"""
    def __init__(self):
        self.jpg = PHOTO.read_bytes()
        self.ctl = dict(zoom=1.0, zoom_max=5.0, pan=0, tilt=0, af=True, focus=.5, hw={"af": True, "focus": True}, sw_zoom=False)

    def latest(self): return self.jpg
    def preview_jpeg(self, size=(640, 360), quality=80): return self.jpg
    def controls(self): return dict(self.ctl)
    def close(self): pass

    def set_control(self, **k):
        self.ctl.update(k)
        return dict(self.ctl)

    def save(self, frame):
        ts, rid = datetime.now(timezone.utc), uuid.uuid4().hex[:12]
        name = f"{ts:%Y%m%d_%H%M%S}_{rid}.jpg"
        (DATA / "images" / name).write_bytes(frame)
        return ts, rid, name

    def ocr(self, frame, ts, rid, img_name):
        time.sleep(.8)
        return S.save_pending({
            "local_id": rid, "captured_at": ts.isoformat(), "run_id": "sim", "meter_type": None, "raw_text": str(VALUE),
            "value": VALUE, "confidence": .97, "image_path": f"images/{img_name}", "source": "sim", "ocr_engine": "sim",
            "synced_at": None, "meter_id": None, "status": "ocr", "confirmed_value": None,
            "model_hint": {"kind": KIND, "kind_conf": .98}}, frame)


class SimEsp32:
    """อ่านคำสั่ง $ ที่ Pi ส่ง พิมพ์ลงจอ แล้วตอบ #T กลับ 10 Hz"""
    NAMES = {"V": "ขับ (mm/s, หมุน)", "S": "หยุด", "E": "หยุดฉุกเฉิน", "C": "ดูดฝุ่น แปรง (%)", "M": "เสา (µs)", "X": "กล้องก้มเงย (µs)"}

    def __init__(self):
        self.master, slave = pty.openpty()
        self.port = os.ttyname(slave)
        self.mute, self.shown = False, None
        self.v = self.w = self.mast = self.cam = self.suction = self.brush = 0
        self.last_v = 0.0

    def rx(self):
        buf = b""
        while True:
            buf += os.read(self.master, 4096)
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                f = P.decode(line + b"\n")
                if f and f.kind == "$": self.on(f.type, f.fields[2:])

    def on(self, t, args):
        if t in self.NAMES and (t, args) != self.shown:          # หน้าเว็บส่งซ้ำตลอดระหว่างขับ พิมพ์เฉพาะตอนเปลี่ยน
            self.shown = (t, args)
            print(f"{time.strftime('%H:%M:%S')}  {t}  {self.NAMES[t]}  {' '.join(map(str, args))}", flush=True)
        n = [int(a) for a in args] if t in "VCMX" else []
        if t == "V": self.v, self.w, self.last_v = n[0], n[1], time.monotonic()
        elif t in "SE": self.v = self.w = 0
        elif t == "C": self.suction, self.brush = n[0], n[1]
        elif t == "M": self.mast = n[0]
        elif t == "X": self.cam = n[0]
        if t == "E": self.suction = self.brush = 0

    def tx(self):
        t0 = time.monotonic()
        while True:
            if not self.mute:
                go = time.monotonic() - self.last_v < .3         # คำสั่งขับขาด 0.3 s = หยุดเอง
                v, w = (self.v, self.w) if go else (0, 0)
                os.write(self.master, P.encode("#", "T", int((time.monotonic() - t0) * 1000), int(go), v, w, v, v, self.mast, self.cam,
                                               0, 0, 0, (8 if self.suction else 0) | (16 if self.brush else 0)))
            time.sleep(.1)

    def keys(self):
        for _ in sys.stdin:
            self.mute = not self.mute
            print("ESP32 เงียบแล้ว (กด Enter ให้กลับมาตอบ)" if self.mute else "ESP32 กลับมาตอบแล้ว", flush=True)


class WebFiles(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve_web():
    handler = functools.partial(WebFiles, directory=str(ROOT / "aria/web"))
    try:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", WEB_PORT), handler)
    except OSError:
        print(f"พอร์ต {WEB_PORT} มีโปรแกรมอื่นใช้อยู่ (อาจเป็นเว็บ ARIA ที่เปิดไว้แล้ว) ข้ามการเปิดเว็บ")
        return
    threading.Thread(target=srv.serve_forever, daemon=True).start()


if __name__ == "__main__":
    esp = SimEsp32()
    W.start_daemon(esp.port, SimCamera())
    for job in (esp.rx, esp.tx, esp.keys): threading.Thread(target=job, daemon=True).start()
    serve_web()
    print(f"""
หน้าขับ       http://localhost:{PI_PORT}/drive
เว็บ ARIA     http://localhost:{WEB_PORT}/?mock&pi=on   (ตั้งค่า > ที่อยู่หุ่น ใส่ localhost:{PI_PORT})
กด Enter = ให้ ESP32 เงียบ/กลับมา   Ctrl+C = ปิด
คำสั่งที่หุ่นได้รับ:""", flush=True)
    uvicorn.run(W.app, host="127.0.0.1", port=PI_PORT, log_level="warning", timeout_graceful_shutdown=1)
