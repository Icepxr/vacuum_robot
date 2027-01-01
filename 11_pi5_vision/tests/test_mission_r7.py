"""สนามจำลองและเส้นทาง R7_v2 · รัน: python3 11_pi5_vision/tests/test_mission_r7.py (หรือ pytest)"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mission_r7 import world as W                                  # noqa: E402
from mission_r7.mission import E, N, Mission                       # noqa: E402
from mission_r7.routes import START, Comb                          # noqa: E402
from mission_r7.run import batch, once, summary                    # noqa: E402
from mission_r7.sim import Sim                                     # noqa: E402


class Ram(Mission):
    """วิ่งใส่เทปขวาด้วยความเร็วคงที่ โดยไม่ชะลอเอง ให้เหลือแต่ส่วนหยุดของ ESP32"""
    speed = 150.0

    def run(self):
        while self.t < 9:
            yield from self._tick(self.speed, 0)


def ram(v):
    m = Ram((1800.0, 500.0, E)); m.speed = v
    return Sim(m, (1800.0, 500.0, E)).run(), m


def test_field_shape():
    assert W.inside(1250, 500) and W.inside(2000, -500)
    assert not W.inside(1000, -50) and not W.inside(2495, 500) and not W.inside(1505, -500)


def test_stop_distance_matches_note_68():
    for v, touch in ((150.0, False), (300.0, True)):               # 15.8 กับ 54.0 mm เทียบช่วงนำ 44.5 mm
        r, _ = ram(v)
        assert (r.contact_s > 0) is touch, (v, r.contact_s)


def test_esp32_holds_robot_even_if_pi_keeps_driving():
    r, m = ram(150.0)
    assert m.v == 0 and r.contact_s == 0


def test_brush_offset_side():
    """แปรงเยื้องขวา: หันไปทางบวก X แนวกวาดต้องกินลงล่างมากกว่าขึ้นบน"""
    assert -W.BRUSH[1] == 140 and W.BRUSH[3] == 62


def test_tape_fix_corrects_heading_and_distance():
    class Nose(Mission):
        def run(self):
            yield from self._tick(0, 0)
            yield from self.go(2487.5 - 259, 500, E, tape=True)
    start = (1800.0, 500.0, E)
    for sign in (1, -1):
        m = Nose(start)
        s = Sim(m, start, errors=W.Errors(x0=12, th0=sign * math.radians(1.5)))
        s.run()
        assert abs(m.x - s.pose[0]) < 3, (m.x, s.pose)
        assert abs(W.wrap(m.th - s.pose[2])) < math.radians(.8), (m.th, s.pose)


def test_comb_perfect_run():
    r = once(Comb)
    assert r.finished and len(r.shots) == 6 and r.contact_s == 0 and r.t < 180 and r.coverage > .8


def test_slow_robot_still_reads_all_meters():
    r = once(Comb, params=W.Params(v_sweep=150.0, v_back=150.0))
    assert r.finished and len(r.shots) == 6 and r.contact_s == 0 and r.t <= 180


def test_comb_with_errors():
    s = summary(batch(Comb, 24))
    assert s["clean"] >= 22 and s["six"] >= 21, s


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ผ่าน", k)
