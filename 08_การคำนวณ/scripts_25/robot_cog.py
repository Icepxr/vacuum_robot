"""ไฟล์ 25 — CoG ทั้งคัน · ฐานรองรับ · การพลิก · แรงกดล้อ · การยึดเกาะ (Assam3 + แขนในช่อง · 3 ต.ค. 2026)
พิกัด Assam3: x ตามยาว (+x = ฝั่งกล่องท้าย/จอ OLED/เลนส์) · y ตามขวาง · z ขึ้น · หน่วย mm · g
รัน: python3 robot_cog.py
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts_24'))
import arm_scissor as S
import mass_budget as MB          # งบมวล v2 (§25.8) — แขนใช้ PETG/infill/ชุดบนจาก arm_scissor.py (ตั้งค่าตรงกับ MB แล้ว)

G = 9.81
Z_GROUND = 10.9          # [CAD] ปลายดอกยาง (ชิ้นต่ำสุดของ Assam3 z 10.91 · ตัวยาง Ø90.8 ถึง z 14.5)
MU = 0.7                 # [ประมาณการ] ยางบนพื้นสนาม
T_ARM = np.array(json.load(open(os.path.join(HERE, 'arm_transform.json')))['matrix_4x4'])
CASTER = (167.5, 102.5)  # [Asembly2] · ตัวที่ 2 = สะท้อนรอบ y 12.9 [สมมติ]

def items(two_casters=True):
    """รายการ (ชื่อ, มวล g, ตำแหน่ง, ที่มา) ของตัวหุ่น (ไม่รวมแขน) — จาก mass_budget.py · ~~CAD × PLA+ × infill ปรับให้รวม 3,000 g~~ superseded 3 ต.ค. รอบเจ็ด"""
    L = []
    for k, name, m, pos, src in MB.PRINTED + MB.HARDWARE:
        if pos == 'caster': pos = [CASTER[0], CASTER[1], 20.0]
        elif pos == 'caster2':
            if not two_casters: continue
            pos = [CASTER[0], 2 * 12.9 - CASTER[1], 20.0]
        L.append((name, m, pos, src))
    return L

def arm_points(th):
    """มวลและตำแหน่งชิ้นแขนทั้งหมดในพิกัดหุ่นที่มุม θ (ชุดบนใช้ M_TOP_USER ที่ centroid ชุดบน CAD)"""
    out = []
    y_top0 = S.heights(S.TH0)[2]; y_top = S.heights(th)[2]
    top = [p for p in S.parts if S.classify(p) == 'top']
    mt = sum(S.part_mass(p) for p in top)
    ct = sum(np.array(p['com_mm']) * S.part_mass(p) for p in top) / mt
    ct = ct.copy(); ct[1] += y_top - y_top0
    for p in S.parts:
        if S.classify(p) == 'top': continue
        c = np.array(p['com_mm'], float); c[1] = S.y_of(p, th)
        out.append((S.part_mass(p), c))
    out.append((S.M_TOP_USER, ct))
    pts = np.array([c for _, c in out]); ms = np.array([m for m, _ in out])
    w = (T_ARM @ np.c_[pts, np.ones(len(pts))].T).T[:, :3]
    return ms, w

def cog(th, two_casters=True):
    L = items(two_casters)
    ms = [m for _, m, _, _ in L]; ps = [p for _, _, p, _ in L]
    am, ap = arm_points(th)
    M = sum(ms) + am.sum()
    r = (np.sum([m * np.array(p) for m, p in zip(ms, ps)], axis=0) + (am[:, None] * ap).sum(0)) / M
    return M, r, am.sum()

def support(caster=(167.5, 102.5), mirror=False):
    pts = [(37.1, -109.39), (37.1, 134.24), caster]
    if mirror: pts.append((caster[0], 2 * 12.9 - caster[1]))
    # เรียงเป็นรูปหลายเหลี่ยมนูน (ทวนเข็ม)
    c = np.mean(pts, axis=0)
    return sorted(pts, key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))

def stability(r, poly):
    h = r[2] - Z_GROUND; p = np.array(r[:2]); out = []; inside = True
    for i in range(len(poly)):
        a = np.array(poly[i]); b = np.array(poly[(i + 1) % len(poly)])
        e = b - a; n = np.array([e[1], -e[0]]) / np.linalg.norm(e)    # normal ชี้ออก (ทวนเข็ม)
        d = -np.dot(p - a, n)                                         # + = อยู่ข้างใน
        if d < 0: inside = False
        out.append(dict(edge=(tuple(a), tuple(b)), d=d, tip_deg=math.degrees(math.atan2(d, h)), a_tip=G * d / h, dir=n))
    return h, inside, out

def wheel_loads(M, r, pts):
    """แรงกดแต่ละจุด: 3 จุด = แก้ตรง (ΣFz, ΣMx, ΣMy) · 4 จุด = indeterminate → minimum-norm (พื้นแข็ง โครงแข็ง) [ประมาณการ]"""
    A = np.array([[1] * len(pts), [p[0] for p in pts], [p[1] for p in pts]], float)
    b = np.array([M * G / 1000, M * G / 1000 * r[0], M * G / 1000 * r[1]])
    return np.linalg.lstsq(A, b, rcond=None)[0]

if __name__ == '__main__':
    th_min, th_fold_bay = 6.21, 20.25
    for mode, mirror in (('caster 1 ตัว (Asembly2)', False), ('caster 2 ตัวสมมาตร [สมมติ]', True)):
        poly = support(mirror=mirror)
        pts = [(37.1, -109.39), (37.1, 134.24), (167.5, 102.5)] + ([(167.5, 2 * 12.9 - 102.5)] if mirror else [])
        print(f"\n######## {mode} · ฐาน:", [tuple(round(float(v), 1) for v in p) for p in poly])
        for lab, th in (('พับสุด (ถ้าขยายช่อง)', th_min), ('พับสุดในช่องปัจจุบัน', th_fold_bay), ('ยืดสุด', S.TH0)):
            M, r, ma = cog(th, mirror)
            h, inside, st = stability(r, poly)
            N = wheel_loads(M, r, pts)
            a_min = min(s_['a_tip'] for s_ in st)
            print(f"== {lab} θ {th:.2f}° · M {M:.0f} g · CoG ({r[0]:.1f}, {r[1]:.1f}, {r[2]:.1f}) · h {h:.1f} mm · {'ใน' if inside else 'นอก'}ฐาน")
            for s_ in st:
                (ax_, ay_), (bx_, by_) = s_['edge']
                print(f"   ขอบ ({ax_:.0f},{ay_:.0f})→({bx_:.0f},{by_:.0f}): d {s_['d']:6.1f} mm · มุมพลิก {s_['tip_deg']:5.1f}° · a_พลิก {s_['a_tip']:5.2f} m/s²")
            print("   แรงกด N:", [round(float(n), 2) for n in N], f"· ล้อขับรับ {(N[0]+N[1])/(M*G/1000)*100:.0f} % · a ยึดเกาะ μ{MU} {MU*(N[0]+N[1])/(M/1000):.2f} m/s² · guard a_พลิกต่ำสุด/2.5 = {a_min/2.5:.2f} m/s²")

    # ── ทางลาด: แรงขับที่ต้องใช้ vs ที่ยึดเกาะได้ (ไฟล์ 01 §1.4 ใช้ W 30 N) ──
    M, r, _ = cog(S.TH0, True); W = M * G / 1000
    pts = [(37.1, -109.39), (37.1, 134.24), CASTER, (CASTER[0], 2 * 12.9 - CASTER[1])]
    for deg, crr in ((0, 0.05), (0, 0.20), (10, 0.20), (20, 0.20)):
        t = math.radians(deg); need = W * (math.sin(t) + crr * math.cos(t))
        # ขึ้นลาดหันหน้าไป −x (ล้อขับนำ) หรือ +x: น้ำหนักกดล้อขับเปลี่ยนตาม h·sinθ — ใช้แบบคงที่ประมาณ (พื้นเอียงเลื่อน CoG เทียบเท่า h·tanθ)
        for sgn, lab in ((-1, 'ขึ้นลาดไปทาง +x · caster นำ'), (1, 'ขึ้นลาดไปทาง −x · ล้อขับนำ')):
            rr = [r[0] + sgn * (r[2] - Z_GROUND) * math.tan(t), r[1]]
            N = wheel_loads(M * math.cos(t), rr, pts); trac = MU * (N[0] + N[1])
            print(f"ลาด {deg:2d}° Crr {crr}: ต้องการ {need:5.2f} N ({need*0.045/2/0.0980665:4.2f} kgf·cm/ล้อ @r 45 mm) · ยึดเกาะได้ {trac:5.2f} N ({lab}) → {'ผ่าน' if trac >= need else 'ล้อลื่น'}")
