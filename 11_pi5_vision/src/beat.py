#!/usr/bin/env python3
"""
beat.py — บอก ARIA ว่า "หุ่นเปิดอยู่" ทุก 20 วิ ให้ปุ่มเริ่มการทำงานบนเว็บรู้ว่าพร้อมขับไหม (25 ธ.ค. 2026)

ใช้ช่องทางเดิมทั้งหมด (POST /ingest/readings แบบไม่มีแถว + heartbeat · token เดียวกับ sync) — คลาวด์ไม่ต้องแก้อะไร
เป็น process แยกจาก mrc-web และ mrc-sync: ตาย/เน็ตล้ม ไม่กระทบการขับและการส่งข้อมูล
เว็บถือว่าออฟไลน์เมื่อเงียบเกิน 70 วิ (FRESH_MS ใน aria/web/js/start-orb.js) — เปลี่ยน EVERY_S ต้องแก้คู่กัน
โควตา: 129,600 ครั้ง/เดือนถ้าเปิด 24 ชม. (08_การคำนวณ/20 §20.14)
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aria_store as S       # noqa: E402
import sync_supabase as Y    # noqa: E402

EVERY_S = 20
REJECTED_S = 300             # token ผิด/ถูกเพิกถอน — ไม่ยิงถี่ให้เปลืองโควตา


def beat(tok):
    """ส่ง 1 ครั้ง · คืน (วินาทีที่รอก่อนครั้งถัดไป, ข้อความ log)"""
    code, resp = Y.http("POST", "/readings", tok, {"rows": [], "heartbeat": Y.heartbeat(S.sync_counts())})
    if code == 200:
        err = resp.get("heartbeat_error")
        return EVERY_S, f"คลาวด์รับแต่บันทึกไม่ได้: {err}" if err else "ok"
    if code in (401, 403):
        return REJECTED_S, f"token ใช้ไม่ได้ ({code})"
    return EVERY_S, f"ส่งไม่ได้ ({code}): {resp.get('error', resp)}"


def main():
    last = None
    while True:
        t0, tok = time.monotonic(), Y.token()
        try:
            wait, msg = beat(tok) if tok else (REJECTED_S, "ไม่มี token ของอุปกรณ์")
        except Exception as e:                       # noqa: BLE001 — ไฟล์ข้อมูลกำลังถูกเขียน ฯลฯ รอบหน้าลองใหม่
            wait, msg = EVERY_S, f"พัง: {e}"
        if msg != last:                              # log เฉพาะตอนสถานะเปลี่ยน ไม่ให้ journal โตทุก 20 วิ
            print(msg, flush=True); last = msg
        time.sleep(max(1.0, wait - (time.monotonic() - t0)))


if __name__ == "__main__":
    main()
