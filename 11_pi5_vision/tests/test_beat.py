"""beat.py — ใช้ ingest ปลอมเดียวกับ test_sync · heartbeat ไม่มีแถว · ESP32 เงียบ → NOESP · token ผิดต้องไม่ยิงถี่"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import beat as B             # noqa: E402
import sync_supabase as Y    # noqa: E402
from test_sync import FakeIngest, TOKEN, env  # noqa: E402,F401


def test_beat_sends_heartbeat_without_rows(env, monkeypatch):  # noqa: F811
    monkeypatch.setattr(Y, "local_status", lambda: {"cam_ok": True, "warn": "", "link": {"alive": True}})
    assert B.beat(TOKEN) == (B.EVERY_S, "ok")
    body = FakeIngest.calls[-1][2]
    assert body["rows"] == [] and body["heartbeat"]["cam_ok"] is True and body["heartbeat"]["warn"] == ""


def test_warn_codes_for_start_button(env, monkeypatch):  # noqa: F811
    monkeypatch.setattr(Y, "local_status", lambda: {"cam_ok": True, "warn": "NOAIR", "link": {"alive": False}})
    B.beat(TOKEN); assert FakeIngest.calls[-1][2]["heartbeat"]["warn"] == "NOESP"
    monkeypatch.setattr(Y, "local_status", lambda: {})          # mrc-web ไม่รัน
    B.beat(TOKEN); hb = FakeIngest.calls[-1][2]["heartbeat"]; assert hb["cam_ok"] is None and hb["warn"] is None


def test_bad_token_and_dead_network_back_off(env, monkeypatch):  # noqa: F811
    monkeypatch.setattr(Y, "local_status", lambda: {})
    assert B.beat("x" * 43)[0] == B.REJECTED_S
    monkeypatch.setattr(Y, "INGEST_URL", "http://127.0.0.1:1/ingest")
    assert B.beat(TOKEN)[0] == B.EVERY_S
