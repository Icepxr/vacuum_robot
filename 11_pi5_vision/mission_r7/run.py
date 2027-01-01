"""เทียบเส้นทางในสนามจำลอง: รอบสมบูรณ์แบบหนึ่งรอบ แล้วสุ่มความเพี้ยน N รอบ

รันจากโฟลเดอร์ 11_pi5_vision:  python3 -m mission_r7.run [จำนวนรอบ] [--json ไฟล์]
"""
import json
import math
import random
import statistics as st
from multiprocessing import Pool
import sys

from . import world as W
from .routes import ROUTES, START
from .sim import Sim


def noise(rnd, k=1.0):
    """ความเพี้ยนต่อรอบ 1σ ทั้งหมดเป็น [ประมาณการ] ต้องแทนด้วยค่าที่วัดจากหุ่น"""
    g = lambda s: rnd.gauss(0, s * k)
    return W.Errors(x0=g(10), y0=g(10), th0=g(math.radians(1)), dist=g(.01),
                    gyro_scale=g(.005), gyro_drift=g(math.radians(.01)), side=g(.005))


def once(cls, errors=None, seed=1, trace=False, params=None):
    p = params or W.Params()
    return Sim(cls(START, p), START, p, errors, seed, trace).run()


def _one(a):
    cls, i, k, p = a
    return once(cls, noise(random.Random(i), k), i, params=p)


def batch(cls, n, k=1.0, params=None):
    with Pool() as pool:
        return pool.map(_one, [(cls, i, k, params) for i in range(n)], chunksize=4)


def summary(rs):
    return dict(n=len(rs), clean=sum(r.contact_s == 0 for r in rs), finished=sum(r.finished for r in rs),
                six=sum(len(r.shots) == 6 for r in rs), cover=st.mean(r.coverage for r in rs),
                cover_min=min(r.coverage for r in rs), trash=st.mean(r.trash for r in rs),
                t=st.mean(r.t for r in rs), t_max=max(r.t for r in rs), over=max(r.overhang_mm for r in rs))


def main(a):
    n = int(a[0]) if a and a[0].isdigit() else 50
    out = {}
    for cls in ROUTES:
        r = once(cls, trace=True)
        print(f"\n{cls.name}: รอบสมบูรณ์แบบ {r.t} s กวาด {r.coverage:.0%} มิเตอร์ {len(r.shots)}/6 "
              f"แตะเทป {r.contact_s:.1f} s ยื่นเลยเทป {r.overhang_mm:.0f} mm")
        for k in (1, 2):
            print(f"  เพี้ยน {k}σ:", {a: round(b, 3) for a, b in summary(batch(cls, n, k)).items()})
        out[cls.name] = dict(t=r.t, cover=r.coverage, path=r.path, steps=r.steps, shots=r.shots,
                             pile=[[round(x), round(y)] for x, y in r.pile], over=r.overhang_mm, contact=r.contact_s)
    if "--json" in a:
        json.dump(out, open(a[a.index("--json") + 1], "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1:])
