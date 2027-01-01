"""ตัววางแผนภารกิจ R7_v2 (ส่วนที่จะอยู่บน Pi) · รับค่าเซนเซอร์ คืนคำสั่ง (v, w, แปรง, เหตุการณ์) ทีละรอบ

Mission รู้แค่ตำแหน่งที่คำนวณเองจากล้อกับ gyro แล้วแก้ด้วยเทปทุกครั้งที่ตั้งใจวิ่งไปแตะสายตาเซนเซอร์
"""
import math

from . import world as W

N, S, E, WEST = math.pi / 2, -math.pi / 2, 0.0, math.pi
SPIN = 301.0 + 10.0               # ระยะจากแกนหมุนถึงเทปที่หมุนตัวได้โดยไม่มีส่วนใดยื่นข้าม
COVER_R, COVER_L = -W.BRUSH[1], W.BRUSH[3]        # แปรงครอบคลุมขวา 140 ซ้าย 62 mm จากแกนกลาง


class Mission:
    def __init__(self, start, params=None):
        self.p = params or W.Params()
        self.half = W.WHEEL_HALF + self.p.side      # แกนกลางหุ่นห่างขอบเทปเมื่อวิ่งขนาน
        self.x, self.y, self.th = start
        self.th_off = 0.0         # ค่าชดเชยมุม gyro หลังแก้ด้วยเทป
        self.v = self.w = self.t = 0.0
        self.brush = False
        self.events = []
        self.done = set()

    # ── พื้นฐาน ──
    def _tick(self, v, w):
        ev, self.events = self.events, []
        o = yield (v, w, self.brush, ev)
        th = o.th + self.th_off
        mid = (th + self.th) / 2
        self.x += o.ds * math.cos(mid)
        self.y += o.ds * math.sin(mid)
        self.th, self.v, self.w, self.t, self.o = th, o.v, o.w, o.t, o
        return o

    def phase(self, name):
        self.events.append(("phase", name))

    def wait(self, s):
        end = self.t + s
        while self.t < end - 1e-9:
            yield from self._tick(0, 0)

    def turn(self, th):
        """หมุนอยู่กับที่ไปมุม th ทางที่สั้นกว่า"""
        while True:
            e = W.wrap(th - self.th)
            if abs(e) < .006 and abs(self.w) < .05:
                return
            w = math.copysign(min(self.p.w_max, math.sqrt(2 * self.p.alpha * .7 * abs(e)), 6 * abs(e) + .01), e)
            yield from self._tick(0, w)

    def go(self, x, y, th=None, v=None, back=False, tape=False):
        """วิ่งไปจุด (x, y) ให้จบที่มุม th ตามเส้นโค้งเรียบ · tape=True คือวิ่งจนเซนเซอร์หน้าเห็นเทปแล้วแก้ตำแหน่ง"""
        p, sgn = self.p, -1 if back else 1
        v = v or (p.v_back if back else p.v_sweep)
        L = math.hypot(x - self.x, y - self.y)
        if L < 3:
            return
        th = self.th if th is None else th
        x0, y0, t0 = self.x, self.y, self.th
        pts = []
        for i in range(61):
            s = i / 60
            a, b, c, d = 2*s**3 - 3*s**2 + 1, s**3 - 2*s**2 + s, -2*s**3 + 3*s**2, s**3 - s**2
            pts.append((a*x0 + c*x + sgn*L*(b*math.cos(t0) + d*math.cos(th)),
                        a*y0 + c*y + sgn*L*(b*math.sin(t0) + d*math.sin(th))))
        i, seen = 0, [None, None]
        while True:
            while i < 59 and (self.x - pts[i+1][0])*(pts[i+1][0] - pts[i][0]) + (self.y - pts[i+1][1])*(pts[i+1][1] - pts[i][1]) > 0:
                i += 1
            (ax, ay), (bx, by) = pts[i], pts[i+1]
            head = math.atan2(by - ay, bx - ax)
            left = (bx - self.x)*math.cos(head) + (by - self.y)*math.sin(head) \
                + sum(math.dist(pts[k], pts[k+1]) for k in range(i+1, 60))
            if tape and self.o.tape_stop == 1 and abs(self.v) < 1:
                self._fix(seen)
                return
            if not tape and left < 1.5:
                break
            if tape and left < -60:                 # ควรเจอเทปไปแล้วแต่ไม่เจอ
                self.events.append(("surprise",))
                break
            if not tape and self.o.tape_stop == sgn:       # เจอเทปโดยไม่ตั้งใจ: จบท่านี้ ให้ท่าถัดไปพาออก
                self.events.append(("surprise",))
                break
            off = -(self.x - ax)*math.sin(head) + (self.y - ay)*math.cos(head)
            e = W.wrap(head - self.th + (math.pi if back else 0))
            if tape:
                speed = p.v_tape if left < p.slow_zone else min(v, math.sqrt(p.v_tape**2 + 2*p.acc*.8*(left - p.slow_zone)))
            else:
                speed = min(v, math.sqrt(2*p.acc*.8*max(left, 0)) + 8)
            near = (bx, by)
            k = 0
            if i < 58:
                cx, cy = pts[i+2]
                k = W.wrap(math.atan2(cy - by, cx - bx) - head) / max(math.dist(near, pts[i+2]), 1e-6)
            w = speed*k + 3.0*e - .006*off*(speed/150)
            o = yield from self._tick(sgn*speed, max(-p.w_max, min(p.w_max, w)))
            for j in (0, 1):
                if tape and seen[j] is None and o.front[j]:
                    seen[j] = (self.x, self.y, self.th)
        while abs(self.v) > 1:
            yield from self._tick(0, 0)

    def _fix(self, seen):
        """เซนเซอร์หน้าเห็นเทปที่รู้ตำแหน่ง → แก้ระยะตามแนววิ่ง และแก้มุมถ้าเห็นทั้งสองข้าง"""
        q = round(self.th / (math.pi/2)) * (math.pi/2)
        ux, uy = round(math.cos(q)), round(math.sin(q))
        line = {(1, 0): W.ZONE[2], (-1, 0): -W.ZONE[0], (0, 1): W.ZONE[3], (0, -1): -W.ZONE[1]}[(ux, uy)]
        hit = [s for s in seen if s]
        if not hit:
            return
        along = lambda s: s[0]*ux + s[1]*uy
        errs = []
        for j, s in enumerate(seen):
            if s:
                px, py = W.to_field(s, W.FRONT_S[j])
                errs.append((j, line - (px*ux + py*uy)))
        if len(errs) == 2:                          # ซ้าย/ขวาเห็นไม่พร้อมกันกว่าที่คิด = มุมเพี้ยน
            gap = W.FRONT_S[0][1] - W.FRONT_S[1][1]
            dth = -(errs[0][1] - errs[1][1]) / gap
            dth = max(-.1, min(.1, dth)) * .8       # ไม่เชื่อเต็ม เพราะจังหวะอ่านคลาดได้ราว 1 mm
            self.th_off += dth
            self.th += dth
        d = sum(e for _, e in errs) / len(errs)
        self.x += d*ux
        self.y += d*uy

    # ── งานย่อย ──
    def sweep_to_tape(self, x, y, th):
        """กวาดไปข้างหน้าจนเห็นเทป (x, y = ตำแหน่งแกนหมุนตอนที่ควรเห็น)"""
        self.brush = True
        yield from self.go(x, y, th, tape=True)
        self.brush = False

    def water(self, name):
        """อ่านมิเตอร์น้ำจากจุดที่ยืนอยู่: หันหามิเตอร์ ไม่ยกเสา"""
        if name in self.done: return
        self.phase(f"มิเตอร์น้ำ {name}")
        _, mx, my = W.METERS[name]
        yield from self.turn(math.atan2(my - self.y, mx - self.x))
        yield from self.wait(self.p.settle + self.p.still)
        self.events.append(("shot", name))
        yield from self.wait(self.p.shot)
        self.done.add(name)

    def electric(self, one_photo=False):
        """อ่านมิเตอร์ไฟ 3 ตัวจากจุดเดียว: ยกเสาครั้งเดียวแล้วหมุนตัวหาแต่ละตัว"""
        self.phase("มิเตอร์ไฟ 3 ตัว")
        yield from self.wait(self.p.settle + self.p.mast)
        for name in ("E2",) if one_photo else ("E1", "E2", "E3"):
            _, mx, my = W.METERS[name]
            yield from self.turn(math.atan2(my - self.y, mx - self.x))
            yield from self.wait(self.p.still)
            self.events.append(("shot", name))
            yield from self.wait(self.p.shot)
        yield from self.wait(self.p.mast)

    def fan(self):
        yield from self.wait(self.p.fan_gap)
