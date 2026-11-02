"""ไฟล์ 24 §24.10–24.13 — CoG · แรงที่ข้อต่อทุกจุด · ความเค้น · การเอียง  (วัสดุ PETG standard · ผู้ใช้ยืนยัน 3 ต.ค. 2026 รอบเจ็ด · เดิม PLA+)

สถิตยศาสตร์ระนาบของกลไกทั้งชุด (ระนาบหน้า+หลังรวมกันเป็นก้านคู่ · หมุดร่วมแกน):
  วัตถุ: แขนเฟืองล่าง L/R · ก้าน 2n ท่อน · แขนเฟืองบน L/R · แท่นบน  → 3 สมการ/วัตถุ
  ตัวไม่รู้: หมุดฐาน 2×2 · หมุดปลายทุกระดับ (n+1)×2×2 · หมุดกลาง n×2 · หมุดแท่นบน 2×2 · แรงสัมผัสเฟือง 2 · แรงบิดเซอร์โว 1
  n = 3 → 33 สมการ 33 ตัวไม่รู้ (determinate) · แรงเฟืองคิดเฉพาะแนวสัมผัส (แนวดิ่ง) — แรงแยกเฟือง Ft·tan20° บวกเพิ่มที่หมุดเฟืองภายหลัง
รัน: python3 arm_statics.py
"""
import math, json, os
import numpy as np
import arm_scissor as S

# ── วัสดุ PETG standard [สเปก eSUN PETG TDS ค่ากลาง · ยี่ห้อจริง "Generic PETG"] — 3 ต.ค. 2026 รอบเจ็ด · ~~PLA+ 53.3/31.2 MPa, E 2684~~ superseded ──
RHO = 1.27e-3                 # g/mm³
SIG_T_XY, SIG_T_Z = 48.0, 26.0  # MPa แรงดึงแนวชั้น / ข้ามชั้น (TDS 48±10 / 26±5)
E_FLEX = 1687.6               # MPa (โมดูลัสดัดแนว Z — ค่าต่ำกว่า)
KNOCK = 0.5                   # [ประมาณการ] ลดทอนชิ้นพิมพ์จริง (infill ไม่เต็ม · รอยต่อชั้น · รูเจาะ)
SIG_ALLOW = SIG_T_XY * KNOCK  # 24.0 MPa ก้านพิมพ์นอนราบ (แรงในแนวชั้น)
SCREW_D, SCREW_A = 3.0, math.pi / 4 * 2.387 ** 2   # M3 · พื้นที่แกนเกลียว (คิดเกลียวอยู่ในระนาบเฉือน)
TAU_SCREW_ALLOW = 0.6 * 240 / 2    # MPa เหล็ก 4.6: 0.6σy / SF 2 [ประมาณการ — เกรดสกรูยังไม่รู้]
PRESSURE_ANGLE = 20.0         # ° [สมมติ เฟืองมาตรฐาน]
S.RHO_PETG = RHO              # ให้ arm_scissor ใช้ค่าเดียวกัน

L, n, X0, A = S.L, S.N_STAGE, S.X0, S.A
g = 9.81e-3                   # N/g

def mass_groups():
    m = {'stack': 0.0, 'arm_bot': 0.0, 'arm_top': 0.0, 'top_cad': 0.0}
    fr_bot, fr_top, mb, mt = 0.0, 0.0, 0.0, 0.0
    y_bp0, y_tp0, y_top0 = S.heights(S.TH0)
    for p in S.parts:
        c = S.classify(p); mm = S.part_mass(p); y = p.get('com_mm', p['center_mm'])[1]
        if c == 'stack' and p['idx'] != S.SERVO_IDX: m['stack'] += mm
        elif c == 'arm_bot': m['arm_bot'] += mm; fr_bot += mm * (y - S.GEAR_BOT_Y) / (y_bp0 - S.GEAR_BOT_Y)
        elif c == 'arm_top': m['arm_top'] += mm; fr_top += mm * (y_top0 - y) / (y_top0 - y_tp0)
        elif c == 'top': m['top_cad'] += mm
    m['frac_bot'] = fr_bot / m['arm_bot']; m['frac_top'] = fr_top / m['arm_top']
    return m

def solve(th_deg, m_top=S.M_TOP_USER, top_x=0.0, a_x=0.0):
    """a_x = ความเร่งของฐานในระนาบ scissor (m/s²) → แรงเฉื่อย −m·a_x ที่ทุกวัตถุ (d'Alembert) · เพิ่ม 3 ต.ค. 2026 สำหรับแรงเฟือง (§24.16)"""
    M = mass_groups()
    q = S.heights(th_deg); ph = math.radians(S.phi_of(th_deg)); t = math.radians(th_deg)
    xp = X0 + A * math.cos(ph); yb = S.GEAR_BOT_Y; h = L * math.sin(t)
    ybp, ytop = q[0], q[2]
    ylev = [ybp + k * h for k in range(n + 1)]
    # ── วัตถุ ──
    bodies = ['armBL', 'armBR'] + [f'a{k}' for k in range(n)] + [f'b{k}' for k in range(n)] + ['armTL', 'armTR', 'plat']
    bi = {b: i for i, b in enumerate(bodies)}
    unk = []                                  # (ชื่อ, ชนิด)
    def U(name, kind='v'): unk.append((name, kind)); return len(unk) - 1
    rows = 3 * len(bodies)
    eq = []                                   # รายการ (body, ui, ทิศ, จุด) — แรงเวกเตอร์ต่อหน่วย
    Amat = np.zeros((rows, 33 if n == 3 else 11 * n)); bvec = np.zeros(rows)
    cols = []
    def add_force(body, col, fx, fy, px, py, sign=1.0):
        r = 3 * bi[body]
        Amat[r, col] += sign * fx; Amat[r + 1, col] += sign * fy
        Amat[r + 2, col] += sign * (px * fy - py * fx)
    ABOVE = {}
    def joint(name, below, above, px, py):
        """แรงที่ 'below' กระทำต่อ 'above' = (Fx, Fy) · below=None = พื้น"""
        ABOVE[name] = (above,)
        cx = U(name + '.x'); cy = U(name + '.y')
        for col, (fx, fy) in ((cx, (1, 0)), (cy, (0, 1))):
            add_force(above, col, fx, fy, px, py, +1)
            if below: add_force(below, col, fx, fy, px, py, -1)
        return (cx, cy)
    J = {}
    # หมุดฐาน (เฟืองล่าง)
    J['ฐาน L'] = joint('ฐาน L', None, 'armBL', -X0, yb); J['ฐาน R'] = joint('ฐาน R', None, 'armBR', X0, yb)
    # เฟืองล่าง: แรงสัมผัสแนวดิ่งที่ (0, yb) — ซ้ายกระทำต่อขวา
    cg = U('เฟืองล่าง.Ft', 's'); add_force('armBR', cg, 0, 1, 0, yb, +1); add_force('armBL', cg, 0, 1, 0, yb, -1)
    # หมุดปลายแต่ละระดับ
    for k in range(n + 1):
        for side, sx in (('L', -1), ('R', 1)):
            if k == 0: below = 'armB' + side
            else: below = f'a{k-1}' if side == 'R' else f'b{k-1}'
            if k == n: above = 'armT' + side
            else: above = f'a{k}' if side == 'L' else f'b{k}'
            J[f'P{k}{side}'] = joint(f'P{k}{side}', below, above, sx * xp, ylev[k])
    # หมุดกลาง (b กระทำต่อ a)
    for k in range(n):
        J[f'C{k}'] = joint(f'C{k}', f'b{k}', f'a{k}', 0, (ylev[k] + ylev[k + 1]) / 2)
    # แท่นบน ↔ แขนเฟืองบน
    J['แท่น L'] = joint('แท่น L', 'armTL', 'plat', -X0, ytop); J['แท่น R'] = joint('แท่น R', 'armTR', 'plat', X0, ytop)
    cg2 = U('เฟืองบน.Ft', 's'); add_force('armTR', cg2, 0, 1, 0, ytop, +1); add_force('armTL', cg2, 0, 1, 0, ytop, -1)
    # เซอร์โว: คู่ควบ +τ ที่ a_mid · −τ ที่ b_mid
    mid = n // 2; ct = U('τ เซอร์โว', 's')
    Amat[3 * bi[f'a{mid}'] + 2, ct] += 1; Amat[3 * bi[f'b{mid}'] + 2, ct] -= 1
    assert len(unk) == Amat.shape[1], (len(unk), Amat.shape)
    # ── น้ำหนัก (ย้ายไปฝั่งขวาของสมการ) ──
    def weight(body, mass_g, px, py):
        r = 3 * bi[body]; W = mass_g * g
        bvec[r + 1] += W; bvec[r + 2] += px * W     # Σ = 0 → A·x = −F_ext = +W ทิศ y (W ชี้ลง)
        Fi = -mass_g * 1e-3 * a_x                     # แรงเฉื่อยแนว x (N)
        bvec[r] += -Fi; bvec[r + 2] += py * Fi        # A·x = −F_ext · โมเมนต์ภายนอก = −py·Fi
    m_link = M['stack'] / (2 * n)
    for k in range(n):
        yc = (ylev[k] + ylev[k + 1]) / 2
        weight(f'a{k}', m_link, 0, yc); weight(f'b{k}', m_link, 0, yc)
    weight(f'a{mid}', S.M_SERVO, 0, (ylev[mid] + ylev[mid + 1]) / 2)
    for side, sx in (('L', -1), ('R', 1)):
        fb = M['frac_bot']; ft = M['frac_top']
        weight('armB' + side, M['arm_bot'] / 2, sx * (X0 + fb * (xp - X0)), yb + fb * (ybp - yb))
        weight('armT' + side, M['arm_top'] / 2, sx * (X0 + ft * (xp - X0)), ytop - ft * (ytop - ylev[n]))
    weight('plat', m_top, top_x, ytop + 30)
    sol, res, rank, _ = np.linalg.lstsq(Amat, bvec, rcond=None)
    assert rank == Amat.shape[1], f'ระบบไม่ determinate (rank {rank})'
    out = {name: sol[i] for i, (name, _) in enumerate(unk)}
    joints = {}
    for jn, (cx, cy) in J.items():
        Fx, Fy = sol[cx], sol[cy]; joints[jn] = (Fx, Fy, math.hypot(Fx, Fy))
    # แรงแยกเฟือง Ft·tan(α) เข้าหมุดเฟือง
    fr_b = abs(out['เฟืองล่าง.Ft']) * math.tan(math.radians(PRESSURE_ANGLE))
    fr_t = abs(out['เฟืองบน.Ft']) * math.tan(math.radians(PRESSURE_ANGLE))
    # ── โมเมนต์ดัดในก้าน: คิดทั้งสองฝั่งหมุดกลาง (ก้านที่เซอร์โวคร่อมต่างกัน τ) ──
    def force_on(body, jn):
        Fx, Fy, _ = joints[jn]
        # หาว่า body เป็น above (+F) หรือ below (−F) ของหมุดนี้
        return (Fx, Fy) if body in ABOVE[jn] else (-Fx, -Fy)
    link_M = {}
    for k in range(n):
        yc = (ylev[k] + ylev[k + 1]) / 2
        for nm in (f'a{k}', f'b{k}'):
            lo_side = 'L' if nm[0] == 'a' else 'R'; hi_side = 'R' if nm[0] == 'a' else 'L'
            ms = []
            for jn, side, y in ((f'P{k}{lo_side}', lo_side, ylev[k]), (f'P{k+1}{hi_side}', hi_side, ylev[k + 1])):
                fx, fy = force_on(nm, jn); px = -xp if side == 'L' else xp
                mw = (m_link / 2) * g * (px / 2)            # น้ำหนักครึ่งก้านที่ L/4 (ทิศลง)
                ms.append(abs(px * fy - (y - yc) * fx - mw))
            link_M[nm] = max(ms)
    return dict(theta=th_deg, xp=xp, ylev=ylev, ytop=ytop, joints=joints, tau=out['τ เซอร์โว'],
                Ft_bot=out['เฟืองล่าง.Ft'], Ft_top=out['เฟืองบน.Ft'], Fr_bot=fr_b, Fr_top=fr_t, link_M=link_M, masses=M)

def cog(th_deg, m_top=S.M_TOP_USER):
    """CoG ของชุดแขนทั้งหมด (ฐาน+กลไก+ชุดบน) ในพิกัด STL · x,z ใช้ค่าจาก CAD (ไม่เปลี่ยนตาม θ ในแนว z · x สมมาตร)"""
    tot = np.zeros(3); mass = 0.0
    y_top0 = S.heights(S.TH0)[2]
    top_cad = [p for p in S.parts if S.classify(p) == 'top']
    m_top_cad = sum(S.part_mass(p) for p in top_cad)
    ctop = sum(np.array(p['com_mm']) * S.part_mass(p) for p in top_cad) / m_top_cad
    for p in S.parts:
        if S.classify(p) == 'top': continue
        mm = S.part_mass(p); c = np.array(p['com_mm'], float); c[1] = S.y_of(p, th_deg)
        tot += mm * c; mass += mm
    ctop_now = ctop.copy(); ctop_now[1] += S.heights(th_deg)[2] - y_top0
    tot += m_top * ctop_now; mass += m_top
    return tot / mass, mass, ctop_now

def tilt(th_deg, backlash_mm=0.2, clr=(3.38 - 3.0) / 2, a_lat=1.0):
    """การเอียงที่ปลายบน (ยอดชุดบน): หมุดหลวม · backlash เฟือง · ยืดหยุ่นนอกระนาบ"""
    q = S.heights(th_deg); H = q[2] - S.GEAR_BOT_Y; Htip = H + 111.5     # ถึงยอดชุดบน
    span = L * math.cos(math.radians(th_deg)); ph = math.radians(S.phi_of(th_deg))
    w_in = 2 * clr / span * H * (n + 1) / 2                         # สูตรไฟล์ 12 §12.12
    w_out = 2 * clr / S.TRACK_Z * H * (n + 1) / 2
    dphi = backlash_mm / X0                                          # rad ที่เฟือง (รัศมีพิตช์ ≈ x0)
    dy = A * math.cos(ph) * dphi                                     # หมุดซ้าย–ขวาต่างระดับ
    lean_bl = 2 * dy / span                                          # rad (เฟืองล่าง + บน)
    w_bl = lean_bl * Htip
    I = 2 * (2 * S.W_LINK * S.T_LINK) * (S.TRACK_Z / 2) ** 2       # mm⁴ สองระนาบห่าง 85 mm
    k = 0.15 * 3 * E_FLEX * I / H ** 3                               # N/mm [ไฟล์ 12: ×0.15 ข้อต่อ]
    m_top = S.M_TOP_USER
    d_el = m_top * 1e-3 * a_lat / k
    return dict(H=H, Htip=Htip, span=span, w_in=w_in, w_out=w_out, w_bl=w_bl, k=k, d_el=d_el, I=I)

if __name__ == '__main__':
    th_min = 0.5 * math.degrees(math.asin(2 * 10 / L))
    M = mass_groups()
    print(f"PETG ρ {RHO*1e3:.2f} g/cm³ · σ_allow = {SIG_T_XY} × {KNOCK} = {SIG_ALLOW:.1f} MPa · กลไก: ก้าน {M['stack']:.1f} g · แขนล่าง {M['arm_bot']:.1f} · แขนบน {M['arm_top']:.1f} · frac {M['frac_bot']:.2f}/{M['frac_top']:.2f}")
    for th in (th_min, 30.0, S.TH0):
        r = solve(th); c, mtot, ct = cog(th)
        print(f"\n=== θ = {th:.2f}° · τ = {r['tau']:.0f} N·mm (= {r['tau']/S.KGFCM:.2f} kgf·cm) · Ft เฟืองล่าง {r['Ft_bot']:.1f} N · บน {r['Ft_top']:.1f} N")
        print(f"CoG ชุดแขน ({mtot:.0f} g): x {c[0]:.1f} · y {c[1]:.1f} · z {c[2]:.1f} mm   | CoG ชุดบน y {ct[1]:.1f}")
        for jn, (Fx, Fy, F) in r['joints'].items():
            extra = r['Fr_bot'] if jn.startswith('ฐาน') else r['Fr_top'] if jn.startswith('แท่น') else 0
            Fc = math.hypot(F, extra) if extra else F
            per = Fc / 2                                   # แบ่งสองระนาบ
            print(f"  {jn:7s} F={Fc:7.2f} N (Fx {Fx:7.2f} Fy {Fy:7.2f}) → ต่อระนาบ {per:6.2f} N · เฉือน M3 {per/SCREW_A:5.2f} MPa · กดรู {per/(SCREW_D*S.T_LINK):5.2f} MPa")
        for nm, Mc in r['link_M'].items():
            per = Mc / 2
            print(f"  ก้าน {nm}: M_กลาง {Mc:6.0f} N·mm (ต่อระนาบ {per:5.0f}) → σ เปล่า {per/57.6:5.2f} MPa · σ boss {per/126.7:5.2f} MPa")

    print("\n=== การเอียง (ยอดชุดบน) ===")
    for th in (th_min, 30.0, 50.0, S.TH0):
        t_ = tilt(th)
        print(f"θ {th:5.1f}°: หมุดหลวม ในระนาบ ±{t_['w_in']:.2f} · นอกระนาบ ±{t_['w_out']:.2f} mm · backlash 0.2 mm ±{t_['w_bl']:.2f} mm · ยืดหยุ่น k {t_['k']:.1f} N/mm → {t_['d_el']*1000:.1f} µm ต่อ 1 m/s²")
    c0, m0, _ = cog(th_min); c1, m1, _ = cog(S.TH0)
    M_ROBOT = 3270.0   # g งบมวล v2 (ไฟล์ 25 §25.8)
    print(f"\nCoG ชุดแขน: พับ y {c0[1]:.1f} → ยืด y {c1[1]:.1f} mm (จากก้นฐานแขน) · Σm {m1:.0f} g")
    print(f"ΔCoG หุ่นทั้งคัน (M ≈ {M_ROBOT:.0f} g งบมวล v2) = {m1:.0f} × ({c1[1]:.1f} − {c0[1]:.1f}) / {M_ROBOT:.0f} = {m1*(c1[1]-c0[1])/M_ROBOT:.1f} mm")
