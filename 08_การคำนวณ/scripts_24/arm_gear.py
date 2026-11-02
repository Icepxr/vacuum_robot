"""ไฟล์ 24 §24.16–24.17 — เฟืองซิงก์ (รูปทรง · แรงฟัน Lewis) และข้อต่อทุกจุด (มุมหมุน · ระยะเสียดสี)
ค่าเฟืองวัดจาก CAD ด้วย measure_gear_from_stl.py · แรงจาก arm_statics.solve(a_x=…)
รัน: python3 arm_gear.py
"""
import math
import arm_statics as A, arm_scissor as S

M, Z, B, PAIRS, TEETH = 1.25, 16, 25.0, 2, 10       # [CAD]
ALPHA = 20.0                                          # ° [สมมติ]
Y16 = 0.296                                           # Lewis (Shigley ตาราง 14-2, α 20°)
SIG_ALLOW, E, NU = A.SIG_ALLOW, A.E_FLEX, 0.35
TOOTH0 = 90.0                                         # ฟันแรกเฟืองล่างขวาที่ φ + 90° [CAD]

def geom():
    a = math.radians(ALPHA); r = M * Z / 2; ra, rf, rb = r + M, r - 1.25 * M, r * math.cos(a)
    cd = 2 * S.X0; eps = (2 * math.sqrt(ra**2 - rb**2) - cd * math.sin(a)) / (math.pi * M * math.cos(a))
    th_min = 0.5 * math.degrees(math.asin(2 * 10 / S.L)); ph0, ph1 = S.phi_of(th_min), S.phi_of(S.TH0)
    pa = 360 / Z; k_ext, k_fold = (180 - TOOTH0 - ph1) / pa, (180 - TOOTH0 - ph0) / pa
    return dict(r=r, ra=ra, rf=rf, rb=rb, cd=cd, eps=eps, zmin=2 / math.sin(a)**2, ph0=ph0, ph1=ph1, dph=ph1 - ph0,
                teeth=(ph1 - ph0) / pa, arc=r * math.radians(ph1 - ph0), k_ext=k_ext, k_fold=k_fold, margin_ext=(k_ext + 0.5) * pa, th_min=th_min)

def tooth(Ft, share=1.0):
    a = math.radians(ALPHA); F = abs(Ft) * share / PAIRS; sL = F / (B * M * Y16)
    ZE = math.sqrt(E / (2 * math.pi * (1 - NU**2))); ZH = math.sqrt(2 / (math.cos(a)**2 * math.tan(a)))
    return dict(F=F, sL=sL, sf=SIG_ALLOW / sL if sL else float('inf'), sH=ZE * ZH * math.sqrt(F / (B * M * Z) * 2), T=abs(Ft) * M * Z / 2)

if __name__ == '__main__':
    g = geom()
    print(f"m {M} · z {Z} · d {2*g['r']:.1f} · ra {g['ra']:.2f} · rf {g['rf']:.2f} · rb {g['rb']:.2f} · ศูนย์ห่าง {g['cd']:.1f} (m·z {M*Z:.1f}) · ε {g['eps']:.2f} · z_min {g['zmin']:.1f}")
    print(f"φ {g['ph0']:.1f}→{g['ph1']:.1f}° · Δφ {g['dph']:.1f}° = {g['teeth']:.2f} ซี่ · ระยะพิตช์ {g['arc']:.1f} mm · ซี่ที่ขบ {g['k_ext']:.2f}→{g['k_fold']:.2f} · เหลือฝั่งยืด {g['margin_ext']:.0f}° φ")
    print("\nแรงฟัน (Ft รวมทุกคู่) — a_x = ความเร่งฐานในระนาบ scissor:")
    for ax in (0.0, 2.1, 3.0, 5.0):
        worst = (0, 0, 0)
        for i in range(41):
            th = g['th_min'] + (S.TH0 - g['th_min']) * i / 40; r = A.solve(th, a_x=ax)
            for nm in ('Ft_bot', 'Ft_top'):
                if abs(r[nm]) > abs(worst[0]): worst = (r[nm], th, nm)
        t1, t2 = tooth(worst[0]), tooth(worst[0], 2.0)
        print(f"  a {ax:3.1f}: |Ft|max {abs(worst[0]):5.2f} N ({worst[2]} θ {worst[1]:.1f}°) → ต่อคู่ {t1['F']:.2f} N · Lewis {t1['sL']:.3f} MPa SF {t1['sf']:.0f} · คู่เดียวรับหมด SF {t2['sf']:.0f} · σH {t1['sH']:.1f} MPa · T แกน {t1['T']:.0f} N·mm")
    for ex in (5.0, 20.0):
        r = A.solve(g['th_min'], top_x=ex); r2 = A.solve(S.TH0, top_x=ex)
        print(f"  ชุดบนเยื้อง {ex} mm: Ft ล่าง พับ {r['Ft_bot']:.2f} · ยืด {r2['Ft_bot']:.2f} N")
    print("\nแรงหมุดที่ยืดสุด: a 0 vs a 3 m/s²")
    r0, r3 = A.solve(S.TH0), A.solve(S.TH0, a_x=3.0)
    for jn in r0['joints']: print(f"  {jn:7s} {r0['joints'][jn][2]:5.1f} → {r3['joints'][jn][2]:5.1f} N")
    print(f"  τ เซอร์โว {r0['tau']:.0f} → {r3['tau']:.0f} N·mm (ต้องเท่ากัน)")
    # มุมหมุนของข้อต่อต่อเที่ยว (พับ→ยืด)
    dth, dph = S.TH0 - g['th_min'], g['dph']
    print(f"\nมุมหมุน/เที่ยว: แกนเฟือง Δφ {dph:.1f}° · P0/Pn Δθ+Δφ {dth+dph:.1f}° · P1..Pn-1 และหมุดกลาง 2Δθ {2*dth:.1f}°")
    for nm, rot in (('แกนเฟือง', dph), ('P0/Pn', dth + dph), ('P กลาง/C', 2 * dth)):
        print(f"  {nm}: ระยะเสียดสีที่ผิว M3 = 1.5 × {math.radians(rot):.3f} rad = {1.5*math.radians(rot):.2f} mm/เที่ยว")
