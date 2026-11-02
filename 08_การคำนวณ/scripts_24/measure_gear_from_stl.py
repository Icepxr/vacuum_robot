"""ไฟล์ 24 §24.16 — วัดเฟืองซิงก์จากหน้าตัด arm assembly.stl (3 ต.ค. 2026)
ตัดหน้าตัดตั้งฉากแกนเฟือง (แกน z ของ STL) ที่ชิ้นแขนเฟือง แล้วยิงรัศมีจากศูนย์เฟืองทุก 0.5° หาขอบนอก
→ ระยะพิตช์เชิงมุม (จำนวนฟันเทียบเต็มวง) · รัศมีปลาย/โคนฟัน · ความหนาหน้าฟัน
ต้องใช้ trimesh + shapely (venv ใน scratchpad) · รัน: python measure_gear_from_stl.py "<path>/arm assembly.stl"
"""
import sys, numpy as np, trimesh
from shapely.geometry import Point
from shapely.ops import unary_union

# ชิ้นแขนเฟือง (กลางกรอบ ท่า STL) และศูนย์เฟือง — จาก arm_parts_volumes.json idx 13/15/16/12
GEARS = {13: ((10.47, 36.21, -0.75), (10.0, 22.0)), 15: ((-10.43, 36.17, -0.86), (-10.0, 22.0)),
         16: ((10.40, 336.08, -0.96), (10.0, 350.24)), 12: ((-10.49, 336.03, -0.74), (-10.0, 350.24))}

def profile(part, cx, cy, zz):
    s = part.section(plane_origin=[0, 0, zz], plane_normal=[0, 0, 1])
    P, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -zz], [0, 0, 0, 1]]))
    poly = unary_union(P.polygons_full); ang = np.arange(0, 360, 0.5); out = []
    for a in ang:
        t = np.radians(a); r = next((r for r in np.arange(13, 5, -0.02) if poly.contains(Point(cx + r * np.cos(t), cy + r * np.sin(t)))), 0)
        out.append(r)
    return ang, np.array(out)

if __name__ == '__main__':
    m = trimesh.load(sys.argv[1]); parts = m.split(only_watertight=False)
    for idx, (box, (cx, cy)) in GEARS.items():
        part = next(p for p in parts if np.linalg.norm((p.bounds[0] + p.bounds[1]) / 2 - np.array(box)) < 0.3 and p.extents[0] > 20)
        zm = part.bounds.mean(axis=0)[2]; ang, r = profile(part, cx, cy, zm)
        tooth = (r > 11.0) & (r < 11.5); idx_t = np.where(tooth)[0]
        centers = [ang[g].mean() for g in np.split(idx_t, np.where(np.diff(idx_t) > 1)[0] + 1) if len(g)]
        pitch = np.median(np.diff(sorted(centers)))
        print(f"ชิ้น {idx}: ฟันที่ {[round(c, 1) for c in centers]}")
        print(f"   ระยะพิตช์เชิงมุม {pitch:.2f}° → z = {360 / pitch:.1f} · r_ปลาย {r[r < 11.8].max():.2f} · r_โคน {np.percentile(r[(r > 8) & (r < 11.8)], 3):.2f} · หนา {part.extents[2]:.1f} mm")
