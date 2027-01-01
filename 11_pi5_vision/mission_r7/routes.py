"""เส้นทางที่เอามาเทียบกัน · จุดเริ่มเป็นค่าสมมติ เพราะกติกายังไม่ระบุ"""
import math

from . import world as W
from .mission import COVER_L, COVER_R, E, N, S, SPIN, WEST, Mission

Z = W.ZONE
STOP = W.FRONT_S[0][0]                     # แกนหมุนห่างขอบเทปเท่านี้ตอนเซนเซอร์หน้าเห็นเทป
START = (2000.0, -375.0, S)                # กลางส่วนต่อ หันหากำแพงมิเตอร์ไฟ
LAP = 15.0                                 # แนวแปรงซ้อนกัน


def lanes(first, last, n=None):
    """แนวแกนกลางจาก first ไป last ให้แปรงซ้อนกันอย่างน้อย LAP"""
    w = COVER_R + COVER_L - LAP
    n = n or math.ceil(abs(last - first) / w - 1e-9) + 1
    return [first + (last - first) * i / (n - 1) for i in range(n)]


class Base(Mission):
    one_photo = False

    def run(self):
        yield from self._tick(0, 0)
        yield from self.electric(self.one_photo)
        yield from self.fan()
        yield from self.route()
        self.brush = False
        yield from self.wait(.2)


    def time_for(self, s):
        """ยังมีเวลาพอทำงานที่กิน s วินาที (วัดจากสนามจำลอง) ไหม · คิดว่าครึ่งหนึ่งของเวลาเป็นการวิ่ง · อ่านมิเตอร์ครบก่อนเสมอ"""
        return self.t + s * (.5 + 150 / self.p.v_sweep) < self.p.limit - 2

    def water_pair(self):
        """W1 กับ W3 อยู่ตรงข้ามกันที่ X ราว 1,090 ยืนแนวเดียวแล้วหันสองทาง"""
        x = 1092.0
        yield from self.turn(S)
        yield from self.go(x, 405, S)
        yield from self.water("W1")
        yield from self.go(x, 500, S, back=True)
        yield from self.turn(N)
        yield from self.go(x, 600, N)
        yield from self.water("W3")


class BackAndForth(Base):
    """แบบเดิมในไฟล์ 19: วิ่งตามยาว หมุนกลับที่ปลายเลน"""
    name = "ไปแล้วกลับลำ"

    def route(self):
        self.phase("ไปมิเตอร์น้ำ")
        yield from self.turn(N)
        yield from self.go(2000, 480, N)
        yield from self.turn(WEST)
        yield from self.go(1092, 490, WEST)
        yield from self.water_pair()
        yield from self.turn(WEST)
        yield from self.go(325, 685, WEST)
        yield from self.water("W2")
        ys = lanes(Z[1] + self.half, Z[3] - self.half, 6)
        mid = lambda y: min(max(y, Z[1] + SPIN), Z[3] - SPIN)
        yield from self.turn(S)
        yield from self.fan()
        yield from self.go(345, mid(ys[0]), S)
        for i, y in enumerate(ys):
            self.phase(f"เลน {i+1}/{len(ys)}")
            th, sg = (E, 1) if i % 2 == 0 else (WEST, -1)
            x0, x1 = (Z[0], Z[2]) if sg > 0 else (Z[2], Z[0])
            yield from self.turn(th)
            self.brush = True
            if abs(self.y - y) > 20:                          # เลนริมต้องเบี่ยงเข้า เพราะหมุนชิดเทปไม่ได้
                yield from self.go(self.x + sg * 750, y, th)
            yield from self.sweep_to_tape(x1 - sg * STOP, y, th)
            if i + 1 < len(ys):
                room = SPIN if abs(mid(ys[i+1]) - y) < 20 else SPIN + 100
                yield from self.go(x1 - sg * room, mid(ys[i+1]) if room > SPIN else y, th, back=True)


class Comb(Base):
    """หวีสองทิศ: ทุกเลนเริ่มจากที่โล่งแล้ววิ่งเข้าหาเทปตรงๆ ถอยกลับทางเดิม อ่านมิเตอร์น้ำตอนถอย"""
    name = "หวีสองทิศ"
    bottom = True                                             # เก็บแถบชิดเทปล่างด้วยเลนขวากลับ

    def route(self):
        # ครึ่งขวา: เริ่มในส่วนต่อ วิ่งขึ้นหาเทปบน ข้างขวาของหุ่นชิดเทปขวา
        xs = lanes(Z[2] - self.half, W.EXT_X0 + self.half + 59)
        y0 = Z[1] - W.BRUSH[0] - 10
        for i, x in enumerate(xs):
            if i > 1 and not self.time_for(95):                # ที่เหลือหลังจากนี้ต้องพออ่านมิเตอร์น้ำ
                continue
            self.phase(f"ขึ้น {i+1}/{len(xs)}")
            if i == 0:
                yield from self.turn(E)
                yield from self.go(Z[2] - STOP, self.y, E, tape=True)        # ใช้เทปขวาแก้ตำแหน่ง X ก่อน
                yield from self.go(Z[2] - SPIN, self.y, E, back=True)
                yield from self.turn(N)
                yield from self.go(x, -650, N, back=True)
            elif i == 1:                                      # ออกจากเลนชิดเทป: ถอยตรงก่อน ถ้าถอยเฉียงหน้าหุ่นจะเหวี่ยงเข้าเทป
                yield from self.go(xs[0], -520, N, back=True)
                self.brush = True
                yield from self.go(x, -20, N)
            else:
                yield from self.go(x, y0, N, back=True)
            yield from self.sweep_to_tape(x, Z[3] - STOP, N)
        # ครึ่งซ้าย: เริ่มจากครึ่งขวา วิ่งไปทางซ้ายหาเทป
        left = min(xs) - COVER_L + LAP
        x0 = left + W.BRUSH[0]
        last = Z[1] + self.half - COVER_R + COVER_R + COVER_L - LAP + COVER_L if self.bottom else Z[1] + self.half
        ys = lanes(Z[3] - self.half, last)
        yield from self.go(self.x, Z[3] - SPIN, N, back=True)
        yield from self.turn(WEST)
        yield from self.go(x0 + 300, ys[0], WEST, back=True)
        for i, y in enumerate(ys):
            if i > 2 and not self.time_for(11):
                break
            self.phase(f"ซ้าย {i+1}/{len(ys)}")
            if i:
                if i == 2 and "W2" not in self.done:
                    yield from self.go(640, 685, WEST, back=True)
                    yield from self.go(325, 685, WEST)
                    yield from self.water("W2")
                    yield from self.turn(WEST)
                    yield from self.go(1092, 490, WEST, back=True)
                    yield from self.water_pair()
                    yield from self.turn(WEST)
                    yield from self.fan()
                if i == 1:
                    yield from self.go(x0 + 310, ys[0], WEST, back=True)
                    self.brush = True
                    yield from self.go(x0 - 190, y, WEST)
                else:
                    yield from self.go(x0, y, WEST, back=True)
            yield from self.sweep_to_tape(Z[0] + STOP, y, WEST)
        if self.bottom and self.time_for(28):
            self.phase("ชิดเทปล่าง")
            yield from self.go(1050, Z[1] + SPIN + 20, WEST, back=True)
            yield from self.turn(S)
            yield from self.sweep_to_tape(1050, Z[1] + STOP, S)           # แก้ตำแหน่ง Y ก่อนวิ่งชิดเทปล่าง
            yield from self.go(1050, Z[1] + SPIN + 20, S, back=True)
            yield from self.turn(E)
            yield from self.go(Z[0] + 155, Z[1] + self.half, E, back=True)     # ถอยเข้าชิดเทปล่างและเทปซ้าย
            self.brush = True
            yield from self.go(left + 60, Z[1] + self.half, E)


ROUTES = (BackAndForth, Comb)
