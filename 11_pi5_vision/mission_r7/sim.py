"""สนามจำลอง: หุ่นขับสองล้อ เซนเซอร์เทป การเบรก และกรรมการที่ตรวจการแตะเทปกับพื้นที่ที่กวาด

แบ่งหน้าที่เหมือนหุ่นจริง: Sim ทำแทน ESP32 (คุมความเร็ว หยุดเองเมื่อเห็นเทป นับล้อ อ่าน gyro)
ส่วนภารกิจ (mission.py) เห็นแค่ค่าที่เซนเซอร์บอก ไม่เห็นตำแหน่งจริง
ไม่จำลอง: แรงดูด ขยะกลิ้ง ล้อลื่นตอนเร่ง กระแสไฟ และการอ่านตัวเลขจากภาพ
"""
import math
import random
from dataclasses import dataclass, field

import numpy as np

from . import world as W

DT = 0.01
CELL = 5.0


@dataclass
class Obs:
    t: float
    ds: float                     # ระยะที่ encoder นับได้ในรอบนี้
    th: float                     # มุมจาก gyro
    v: float
    w: float
    front: tuple                  # เซนเซอร์เทปหน้า ซ้าย, ขวา
    rear: tuple
    tape_stop: int                # ESP32 หยุดเพราะเห็นเทป: 1 ด้านหน้า, −1 ด้านหลัง, 0 ไม่ได้หยุด


@dataclass
class Result:
    t: float = 0.0
    finished: bool = False
    shots: dict = field(default_factory=dict)        # มิเตอร์ → (เวลา, ระยะ mm, มุมเฉียง °)
    missed: dict = field(default_factory=dict)       # ถ่ายแล้วแต่เล็งไม่โดน
    coverage: float = 0.0
    trash: int = 0
    contact_s: float = 0.0        # เวลาที่แปรง ล้อ หรือลูกกลิ้งอยู่บนเทป
    contact_at: list = field(default_factory=list)
    overhang_mm: float = 0.0      # ตัวหุ่นยื่นเลยขอบเทปมากสุด (ไม่แตะ)
    unplanned: int = 0            # เห็นเทปในจังหวะที่ไม่ได้ตั้งใจเข้าหา
    steps: list = field(default_factory=list)        # (เวลาเริ่ม, ชื่อช่วง)
    path: list = field(default_factory=list)
    mask: object = None
    pile: list = field(default_factory=list)


def _out_depth(x, y):
    d = max(x - W.ZONE[2], y - W.ZONE[3], W.TAPE - x, W.EXT_Y0 - y)
    if y < W.TAPE and x < W.EXT_X0:
        d = max(d, min(W.TAPE - y, W.EXT_X0 - x))
    return max(d, 0.0)


class Sim:
    def __init__(self, mission, start, params=None, errors=None, seed=1, trace=True):
        self.p = params or W.Params()
        self.e = errors or W.Errors()
        x, y, th = start
        self.pose = (x + self.e.x0, y + self.e.y0, th + self.e.th0)
        self.gyro = th
        self.v = self.w = self.t = 0.0
        self.mission = mission
        self.trace = trace
        self.r = Result()
        rnd = random.Random(seed)
        x0, y0, x1, y1 = W.ZONE
        self.r.pile = [(rnd.uniform(x0 + 5, x1 - 5), rnd.uniform(y0 + 5, y1 - 5)) for _ in range(30)]
        nx, ny = int((x1 - x0) / CELL), int((y1 - y0) / CELL)
        self.cx = x0 + (np.arange(nx) + .5) * CELL
        self.cy = y0 + (np.arange(ny) + .5) * CELL
        self.mask = np.zeros((nx, ny), bool)
        self.seen_at = None
        self.latch = 0            # +1 หยุดเพราะเทปหน้า, −1 เทปหลัง
        self._last = None

    def _on_tape(self, p):
        x, y = W.to_field(self.pose, p)
        return not W.inside(x, y) and y > W.EXT_Y0      # กำแพงมิเตอร์ไฟไม่มีเทป

    def _reflex(self, v, w):
        """ส่วนของ ESP32: เห็นเทปด้านที่กำลังวิ่งไป → หน่วง แล้วเบรกเต็ม จนกว่าจะสั่งถอยออก"""
        side = self.latch
        if not side:
            hit = 0
            if self.v > 1 and any(self.front): hit = 1
            elif self.v < -1 and any(self.rear): hit = -1
            if hit and self.seen_at is None:
                self.seen_at = (self.t, hit)
            if self.seen_at and self.t - self.seen_at[0] >= self.p.delay - 1e-9:
                side = self.latch = self.seen_at[1]
                self.seen_at = None
        if side and v * side < 0:
            self.latch = side = 0
        if side:
            return 0.0, 0.0 if abs(self.v) > 1 else w, self.p.brake
        return v, w, self.p.acc

    def step(self, v, w, brush):
        self.front = tuple(self._on_tape(p) for p in W.FRONT_S)
        self.rear = tuple(self._on_tape(p) for p in W.REAR_S)
        v, w, a = self._reflex(v, w)
        dv, dw = a * DT, self.p.alpha * 2 * DT
        v1 = self.v + max(-dv, min(dv, v - self.v))
        w1 = self.w + max(-dw, min(dw, w - self.w))
        vm, wm = (self.v + v1) / 2, (self.w + w1) / 2
        x, y, th = self.pose
        mid = th + wm * DT / 2
        slip = self.e.side * vm * DT
        self.pose = (x + vm * DT * math.cos(mid) - slip * math.sin(mid),
                     y + vm * DT * math.sin(mid) + slip * math.cos(mid), th + wm * DT)
        self.gyro += wm * DT * (1 + self.e.gyro_scale) + self.e.gyro_drift * DT
        self.v, self.w = v1, w1
        self.t += DT
        self._referee(brush and vm > 1)
        return Obs(self.t, vm * DT * (1 + self.e.dist), self.gyro, v1, w1, self.front, self.rear, self.latch)

    def _referee(self, sweeping):
        k = (round(self.pose[0], 1), round(self.pose[1], 1), round(self.pose[2], 3))
        if k != self._last:
            self._last = k
            self._touch = any(not W.inside(*W.to_field(self.pose, p)) for p in W.CONTACT)
            over = max(_out_depth(*W.to_field(self.pose, p)) for p in W.OUTLINE)
            self.r.overhang_mm = max(self.r.overhang_mm, over)
            if sweeping:
                self._sweep()
        if self._touch:
            self.r.contact_s += DT
            if not self.r.contact_at or self.t - self.r.contact_at[-1][0] > 1:
                self.r.contact_at.append((round(self.t, 2), *map(round, self.pose[:2])))

    def _sweep(self):
        x, y, th = self.pose
        c, s = math.cos(th), math.sin(th)
        bx0, by0, bx1, by1 = W.BRUSH
        pts = [W.to_field(self.pose, p) for p in ((bx0, by0), (bx0, by1), (bx1, by0), (bx1, by1))]
        i0, i1 = np.searchsorted(self.cx, [min(p[0] for p in pts), max(p[0] for p in pts)])
        j0, j1 = np.searchsorted(self.cy, [min(p[1] for p in pts), max(p[1] for p in pts)])
        if i0 == i1 or j0 == j1:
            return
        dx, dy = self.cx[i0:i1, None] - x, self.cy[None, j0:j1] - y
        u, n = dx * c + dy * s, -dx * s + dy * c
        self.mask[i0:i1, j0:j1] |= (u >= bx0) & (u <= bx1) & (n >= by0) & (n <= by1)

    def _photo(self, name):
        """ถ่ายโดนเมื่อหุ่นนิ่งและมิเตอร์อยู่ใกล้กลางภาพ · ไม่ได้บอกว่าอ่านเลขออก"""
        kind, mx, my = W.METERS[name]
        lx, ly = W.to_field(self.pose, (W.LENS_X, 0.0))
        off = abs(W.wrap(math.atan2(my - ly, mx - lx) - self.pose[2]))
        d = math.hypot(mx - lx, my - ly)
        lo, hi = W.SIGHT[kind]
        ok = off < math.radians(15) and lo <= d <= hi and abs(self.v) < 1 and abs(self.w) < .01
        rec = (round(self.t, 1), round(d), round(math.degrees(off), 1))
        (self.r.shots if ok else self.r.missed)[name] = rec

    def run(self):
        gen = self.mission.run()
        cmd = next(gen)
        n = 0
        while self.t < self.p.limit:
            for ev in cmd[3]:
                if ev[0] == "shot": self._photo(ev[1])
                elif ev[0] == "phase": self.r.steps.append((round(self.t, 1), ev[1]))
                elif ev[0] == "surprise": self.r.unplanned += 1
            obs = self.step(*cmd[:3])
            if self.trace and n % 10 == 0:
                self.r.path.append((round(self.t, 1), round(self.pose[0]), round(self.pose[1]),
                                    round(self.pose[2], 3), int(cmd[2])))
            n += 1
            try:
                cmd = gen.send(obs)
            except StopIteration:
                self.r.finished = True
                break
        self.r.t = round(self.t, 1)
        self.r.coverage = float(self.mask.mean())
        x0, y0 = W.ZONE[:2]
        self.r.trash = sum(bool(self.mask[min(int((x - x0) / CELL), self.mask.shape[0] - 1),
                                          min(int((y - y0) / CELL), self.mask.shape[1] - 1)]) for x, y in self.r.pile)
        self.r.mask = self.mask
        return self.r
