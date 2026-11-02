"""ไฟล์ 24 — กลไกยก scissor แบบเฟืองซิงก์ (arm assembly.stl 3 ต.ค. 2026)
อินพุตเรขาคณิตวัดจาก STL (ดู §24.1) · มวล: ชุดบน 260 g [ผู้ใช้แจ้ง] · MG996R 55 g [datasheet] · ชิ้นพิมพ์ = ปริมาตร CAD × ρ PETG × f_infill
รัน: python3 arm_scissor.py
"""
import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))

# ── เรขาคณิต [วัดจาก CAD] ─────────────────────────────────────────
L = 93.0                       # ระยะหมุด–หมุด ก้าน X (รูปลาย ±46.5 + รูกลาง)
N_STAGE = 3                    # X เต็ม 3 ชั้น
X0 = 10.0                      # ครึ่งระยะศูนย์เฟืองคู่ (เฟืองที่ x = ±10.0)
GEAR_BOT_Y, GEAR_TOP_Y0 = 22.0, 350.24
PIN_BOT = (18.09, 57.60)       # หมุดปลาย X ล่าง (ท่าใน STL)
A = math.hypot(PIN_BOT[0] - X0, PIN_BOT[1] - GEAR_BOT_Y)   # ความยาวแขนเฟือง ≈ 36.5 mm
TH0 = math.degrees(math.asin((143.28 - 57.60) / L))        # มุมก้านในท่า STL ≈ 67.1°
W_LINK, T_LINK, D_BOSS, D_HOLE = 8.0, 5.4, 12.0, 3.38      # หน้าตัดก้าน · boss กลาง · รู M3
TRACK_Z = 23.15 - (-61.85)     # ระยะระนาบหน้า–หลัง ≈ 85.0 mm

def phi_of(th_deg):
    """มุมแขนเฟือง φ จากเงื่อนไขหมุดปลาย: X0 + A cosφ = (L/2) cosθ"""
    c = ((L / 2) * math.cos(math.radians(th_deg)) - X0) / A
    c = max(-1.0, min(1.0, c))
    return math.degrees(math.acos(c))

PHI0 = phi_of(TH0)

def heights(th):
    ph = math.radians(phi_of(th)); t = math.radians(th)
    y_bp = GEAR_BOT_Y + A * math.sin(ph)                 # หมุดปลาย X ล่าง
    y_tp = y_bp + N_STAGE * L * math.sin(t)              # หมุดปลาย X บน
    y_top = y_tp + A * math.sin(ph)                      # แกนเฟืองบน (= ชุดบน)
    return y_bp, y_tp, y_top

# ── มวล ───────────────────────────────────────────────────────────
RHO_PETG = 1.27e-3             # g/mm³ PETG standard [สเปก eSUN PETG] — 3 ต.ค. 2026 (รอบเจ็ด) ผู้ใช้ยืนยันแขนพิมพ์ PETG (slicer) · ~~PLA+ 1.23~~ superseded
F_INFILL = 0.935               # สัดส่วนเนื้อเฉลี่ย = มวล slicer เพลตแขน 390.6 g / CAD ตัน PETG 417.9 g (scripts_25/mass_budget.py) · ~~1.0~~ superseded
M_TOP_USER = 305.8             # g ชุดบน = ชิ้นพิมพ์ 187.8 + BRIO 63 + MG996R แกนกล้อง 55 [คำนวณ · mass_budget.py] · ~~260 (ผู้ใช้แจ้ง)~~ superseded 3 ต.ค. รอบเจ็ด
M_SERVO = 55.0                 # g [datasheet MG996R]
SERVO_IDX = 7

parts = json.load(open(os.path.join(HERE, 'arm_parts_volumes.json')))
sinth0, sinph0 = math.sin(math.radians(TH0)), math.sin(math.radians(PHI0))
y_bp0, y_tp0, y_top0 = heights(TH0)

def classify(p):
    y = p['center_mm'][1]
    if p['idx'] in (1, 2) or y > 345: return 'top'
    if y < 30: return 'base'
    if y < y_bp0: return 'arm_bot'
    if y <= y_tp0: return 'stack'
    return 'arm_top'

def part_mass(p):
    return M_SERVO if p['idx'] == SERVO_IDX else p['vol_mm3'] * RHO_PETG * F_INFILL

def y_of(p, th):
    cls = classify(p); y0 = p.get('com_mm', p['center_mm'])[1]   # 3 ต.ค.: ใช้จุดศูนย์มวลจริงของชิ้น (เดิมใช้กลางกรอบ)
    y_bp, y_tp, y_top = heights(th)
    s_ph = math.sin(math.radians(phi_of(th))) / sinph0
    s_th = math.sin(math.radians(th)) / sinth0
    if cls == 'base': return y0
    if cls == 'arm_bot': return GEAR_BOT_Y + (y0 - GEAR_BOT_Y) * s_ph
    if cls == 'stack': return y_bp + (y0 - y_bp0) * s_th
    if cls == 'arm_top': return y_top - (y_top0 - y0) * s_ph
    return y_top + (y0 - y_top0)

def U(th, m_top=M_TOP_USER):
    """พลังงานศักย์ (N·mm) · ชุดบนใช้มวลที่ผู้ใช้แจ้งแทนปริมาตร CAD"""
    g = 9.81e-3   # N/g
    u = m_top * g * heights(th)[2]
    for p in parts:
        if classify(p) == 'top': continue
        u += part_mass(p) * g * y_of(p, th)
    return u

def torque_servo(th, m_top=M_TOP_USER, dth=0.01):
    """τ = dU/dψ · ψ = มุมสัมพัทธ์ระหว่างก้านคู่ที่เซอร์โวคร่อม = 2θ → τ = (dU/dθ)/2  [N·mm]"""
    d = (U(th + dth, m_top) - U(th - dth, m_top)) / math.radians(2 * dth)
    return d / 2

KGFCM = 98.0665   # N·mm ต่อ kgf·cm

if __name__ == '__main__':
    print(f"A = {A:.2f} mm · θ0 = {TH0:.2f}° · φ0 = {PHI0:.2f}° · track z = {TRACK_Z:.1f} mm")
    grp = {}
    for p in parts:
        c = classify(p); grp.setdefault(c, [0, 0]); grp[c][0] += part_mass(p); grp[c][1] += 1
    for k, (m, n) in grp.items(): print(f"  กลุ่ม {k:8s} {n:3d} ชิ้น  {m:7.1f} g (PETG × infill 0.935 · servo 55 g · ชุดบนใช้ M_TOP_USER)")
    # เกณฑ์ชนกันของก้านขนานในระนาบเดียว: ระยะตั้งฉาก L sinθ cosθ ≥ boss/2 + w/2
    gap_need = D_BOSS / 2 + W_LINK / 2
    th_min = 0.5 * math.degrees(math.asin(2 * gap_need / L))
    print(f"θ_min (ก้านชน boss) = ½·asin(2×{gap_need}/{L}) = {th_min:.2f}°")
    print(" θ°    φ°    H_pivot  y_top   τ(ชุดบน)  τ(95 g)  kgf·cm(ชุดบน)  ψ จากพับ")
    for th in [th_min, 10, 15, 20, 30, 40, 50, 60, TH0]:
        y_bp, y_tp, y_top = heights(th)
        t260 = torque_servo(th); t95 = torque_servo(th, 95.0)
        print(f"{th:5.1f} {phi_of(th):5.1f} {y_top - GEAR_BOT_Y:8.1f} {y_top:7.1f} {t260:8.0f} {t95:8.0f} {t260 / KGFCM:9.2f}   {2 * (th - th_min):6.1f}°")
    # ระยะแกว่งในระนาบ (สูตรไฟล์ 12 §12.12): wander = (2·clr/track)·Σ(H − z_k + H/n) = (2·clr/track)·H(n+1)/2
    for th in [30, 50, TH0]:
        H = heights(th)[2] - GEAR_BOT_Y; track_x = L * math.cos(math.radians(th))
        for clr in (0.10, 0.19):
            w_in = 2 * clr / track_x * H * (N_STAGE + 1) / 2
            w_out = 2 * clr / TRACK_Z * H * (N_STAGE + 1) / 2
            print(f"wander θ={th:4.1f}° H={H:5.1f} track_x={track_x:5.1f} clr={clr}: ในระนาบ ±{w_in:4.1f} mm · ออกนอกระนาบ ±{w_out:4.1f} mm")
