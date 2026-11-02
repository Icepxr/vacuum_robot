// เสายก scissor เฟืองซิงก์ — พอร์ตจาก 08_การคำนวณ/scripts_24/arm_scissor.py (ไฟล์ 24)
// เรขาคณิตวัดจาก arm assembly.stl (3 ต.ค. 2026) · ข้อกำหนดใหม่ตามชุดนี้ (C58)

export const LIFT_DEFAULTS = Object.freeze({
  L: 93.0,          // [CAD] หมุด–หมุด
  n: 3,             // [CAD] X เต็ม 3 ชั้น
  x0: 10.0,         // [CAD] ครึ่งระยะศูนย์เฟืองคู่
  A: 36.51,         // [CAD] แขนเฟือง ศูนย์เฟือง → หมุดปลาย X
  yBot: 22.0,       // [CAD] แกนเฟืองล่างเหนือฐาน
  topAbove: 111.5,  // [CAD] ส่วนเหนือแกนเฟืองบน (461.7 − 350.2)
  w: 8.0, t: 5.4, dBoss: 12.0, dHole: 3.38, dScrew: 3.0,   // [CAD] ก้าน + รู · สกรู M3 [สมมติเต็มขนาด]
  track: 85.0,      // [CAD] ระยะระนาบหน้า–หลัง
  mTop: 305.8,      // g ชุดบน = ชิ้นพิมพ์ 187.8 + BRIO 63 + MG996R แกนกล้อง 55 [คำนวณ · ไฟล์ 25 §25.8] · ~~260 ผู้ใช้แจ้ง~~
  mServo: 55,       // g [datasheet MG996R]
  rho: 1.27,        // g/cm³ PETG standard [สเปก eSUN PETG] — ผู้ใช้ยืนยัน 3 ต.ค. รอบเจ็ด (slicer) · ~~PLA+ 1.23~~
  infill: 0.935,    // สัดส่วนเนื้อ = slicer แขน 390.6 g / CAD ตัน PETG 417.9 g [คำนวณ] · ~~1.0~~
  eta: 1.0,         // ประสิทธิภาพข้อต่อ · 1.0 = ไม่คิดความฝืด · ไฟล์ 12 ใช้ 0.65
  stall6: 11.0, stall48: 9.4,   // kgf·cm [datasheet MG996R]
  sigmaAllow: 24.0, // MPa PETG: 48 (แนวชั้น · TDS eSUN PETG) × 0.5 ลดทอนชิ้นพิมพ์ [ประมาณการ] · ~~PLA+ 26.6~~
  eFlex: 1688,      // MPa PETG โมดูลัสดัดแนว Z [สเปก eSUN PETG] · ~~PLA+ 2684~~
  backlash: 0.2,    // mm ระยะคลอนเฟือง [สมมติ — ยังไม่วัด]
  screwCoreA: Math.PI / 4 * 2.387 ** 2, tauScrewAllow: 72,   // M3 พื้นที่แกน · เหล็ก 4.6 0.6σy/2 [ประมาณการ]
  mRobot: 3270,     // g งบมวล v2 (ไฟล์ 25 §25.8) · ~~3000 ผู้ใช้ประมาณ~~
  // การแปลงองศาบนหน้าขับ ↔ θ (drive.js C48/C49: d = (µs − µs₀)/US_PER_DEG × sign)
  usZero: 2500,     // µs ที่ตั้งเป็น 0° (ค่าเริ่มต้นหน้าขับถ้ายังไม่ได้ตั้ง) — ควรตั้งที่ท่าพับ
  usPerDeg: 2000 / 180,   // µs/° สเกลที่หน้าขับใช้ [สมมติ 0–180° = 500–2500 µs · ยังไม่ได้วัดกับ MG996R ตัวนี้ (C8)]
  liftInv: true,    // true = พัลส์สั้นลงแล้วเสาขึ้น (C42)
  thAtZero: null,   // θ ที่ 0° · null = θ_min เรขาคณิต
  usMin: 300, usMax: 2500,  // เฟิร์มแวร์ MAST_US_MIN/MAX (pins.h · C48)
  // เฟืองซิงก์ (ไฟล์ 24 §24.16 · วัดจากหน้าตัด arm assembly.stl 3 ต.ค. 2026)
  gearM: 1.25,      // [CAD] โมดูล = วงพิตช์ 20 mm (ศูนย์ห่าง) / 16 ฟัน · ปลายฟัน 11.24 = r + m ✓
  gearZ: 16,        // [CAD] ฟันเทียบเต็มวง (ระยะพิตช์เชิงมุม 22.5°) · มีฟันจริง 10 ซี่ในเซกเตอร์
  gearTeeth: 10,    // [CAD] ฟันที่พิมพ์จริงต่อเฟือง
  gearB: 25,        // [CAD] หน้ากว้างฟัน
  gearPairs: 2,     // [CAD] คู่เฟืองต่อปลาย (z −0.8 / −37.9 สมมาตรรอบกลางระนาบ −19.35)
  gearRaCad: 11.24, gearRfCad: 8.52, gearHubR: 6.6,   // [CAD] รัศมีปลายฟัน / โคนฟัน / ดุมนอกเซกเตอร์
  alpha: 20,        // ° มุมกด [สมมติ เฟืองมาตรฐาน — วัดจาก STL ไม่ได้ละเอียดพอ]
  gearShare: 1,     // 1 = 2 คู่แบ่งแรงเท่ากัน · 2 = คู่เดียวรับหมด (เผื่อคลาดจากการพิมพ์)
  nu: 0.38,         // อัตราส่วนปัวซอง PETG [ประมาณการ]
  ax: 3.0,          // m/s² ความเร่งฐานในระนาบ scissor (= แนวยาวหุ่น) ≈ ขีดยึดเกาะล้อ 2.96 (แถบหุ่นทั้งคัน) [ประมาณการ]
  ex: 0,            // mm ชุดบนเยื้องจากกลาง [สมมติ]
});
const TOOTH0 = 90.0;   // [CAD] ฟันแรกของเฟืองล่างขวาอยู่ที่ φ + 90° (ท่า STL ฟันที่ 167.2° เมื่อ φ 77.2°)
export const TH0 = Math.asin((143.28 - 57.60) / 93.0) * 180 / Math.PI;   // ท่าใน STL ≈ 67.12°
const D2R = Math.PI / 180, KGFCM = 98.0665, G = 9.81e-3;  // N/g
export { KGFCM };

export function phiOf(th, p) {
  const c = Math.max(-1, Math.min(1, ((p.L / 2) * Math.cos(th * D2R) - p.x0) / p.A));
  return Math.acos(c) / D2R;
}
export function thetaMin(p) { return 0.5 * Math.asin(Math.min(1, 2 * (p.dBoss / 2 + p.w / 2) / p.L)) / D2R; }
export function pose(th, p) {
  const ph = phiOf(th, p), s = Math.sin(ph * D2R), c = Math.cos(ph * D2R);
  const yBp = p.yBot + p.A * s, yTp = yBp + p.n * p.L * Math.sin(th * D2R), yTop = yTp + p.A * s;
  return { th, ph, xPin: p.x0 + p.A * c, yBp, yTp, yTop, H: yTop - p.yBot, total: yTop + p.topAbove, pinSpan: p.L * Math.cos(th * D2R) };
}

// ── มวลจากชิ้น CAD: แบ่งกลุ่มตามตำแหน่งในท่า STL แล้วเก็บ "สัดส่วน" ไว้ใช้กับทุกท่า ──
export function buildMassModel(parts, p = LIFT_DEFAULTS) {
  const P0 = { ...LIFT_DEFAULTS };
  const q = pose(TH0, P0);
  const items = [];
  for (const [idx, vol, yBox, cx, cy, cz] of parts) {
    const y = yBox;
    let grp;
    if (idx === 1 || idx === 2 || y > 345) grp = 'top';
    else if (y < 30) grp = 'base';
    else if (y < q.yBp) grp = 'armBot';
    else if (y <= q.yTp) grp = 'stack';
    else grp = 'armTop';
    const frac = grp === 'armBot' ? (y - P0.yBot) / (q.yBp - P0.yBot)
      : grp === 'stack' ? (y - q.yBp) / (q.yTp - q.yBp)
      : grp === 'armTop' ? (q.yTop - y) / (q.yTop - q.yTp) : 0;
    const yc = cy ?? yBox;
    const fracC = grp === 'armBot' ? (yc - P0.yBot) / (q.yBp - P0.yBot) : grp === 'stack' ? (yc - q.yBp) / (q.yTp - q.yBp) : grp === 'armTop' ? (q.yTop - yc) / (q.yTop - q.yTp) : 0;
    items.push({ idx, vol, grp, frac: fracC, servo: idx === 7, com: [cx ?? 0, yc, cz ?? 0], dyTop: yc - q.yTop });
  }
  return items;
}
export function partMass(it, p) { return it.servo ? p.mServo : it.vol * 1e-3 * p.rho * p.infill; }
export function groupMasses(items, p) {
  const g = {}; for (const it of items) g[it.grp] = (g[it.grp] || 0) + partMass(it, p); return g;
}
function yOf(it, q, p) {
  if (it.grp === 'armBot') return p.yBot + it.frac * (q.yBp - p.yBot);
  if (it.grp === 'stack') return q.yBp + it.frac * (q.yTp - q.yBp);
  if (it.grp === 'armTop') return q.yTop - it.frac * (q.yTop - q.yTp);
  return 0;   // base คงที่ — ไม่มีผลต่ออนุพันธ์ · top ใช้ mTop ที่ผู้ใช้แจ้ง
}
export function potential(th, items, p, mTop = p.mTop) {
  const q = pose(th, p); let u = mTop * G * q.yTop;
  for (const it of items) if (it.grp !== 'top' && it.grp !== 'base') u += partMass(it, p) * G * yOf(it, q, p);
  return u;   // N·mm
}
/** τ = (dU/dθ)/2 / η  [N·mm] · ψ = 2θ (เซอร์โวคร่อมก้านคู่ที่หมุดกลาง) */
export function servoTorque(th, items, p, mTop = p.mTop) {
  const d = 0.01, dU = (potential(th + d, items, p, mTop) - potential(th - d, items, p, mTop)) / (2 * d * D2R);
  return dU / 2 / p.eta;
}
export function linkStress(tau, p) {
  const zPlain = p.t * p.w * p.w / 6, zBoss = p.t * (p.dBoss ** 3 - p.dHole ** 3) / (6 * p.dBoss), M = tau / 2;
  return { M, zPlain, zBoss, sPlain: M / zPlain, sBoss: M / zBoss, sf: p.sigmaAllow / (M / zPlain) };
}
/** สูตรไฟล์ 12 §12.12: wander = (2·clr/track)·H·(n+1)/2 */
export function wander(th, p, clr = (p.dHole - p.dScrew) / 2) {
  const q = pose(th, p), k = q.H * (p.n + 1) / 2;
  return { clr, inPlane: 2 * clr / q.pinSpan * k, outPlane: 2 * clr / p.track * k, pinSpan: q.pinSpan, H: q.H };
}
export function sweep(items, p, thMax = TH0, N = 60) {
  const t0 = thetaMin(p), out = [];
  for (let i = 0; i <= N; i++) { const th = t0 + (thMax - t0) * i / N; out.push({ th, ...pose(th, p), tau: servoTorque(th, items, p) }); }
  return out;
}

// ── CoG ของชุดแขน (ไฟล์ 24 §24.11) ──
export function cog(th, items, p) {
  const q = pose(th, p); let m = 0, sx = 0, sy = 0, sz = 0, mtc = 0, tx = 0, tz = 0, tdy = 0;
  for (const it of items) {
    if (it.grp === 'top') { const mm = partMass(it, p); mtc += mm; tx += mm * it.com[0]; tz += mm * it.com[2]; tdy += mm * it.dyTop; continue; }
    const mm = partMass(it, p), y = it.grp === 'base' ? it.com[1] : yOf(it, q, p);
    m += mm; sx += mm * it.com[0]; sy += mm * y; sz += mm * it.com[2];
  }
  const top = mtc ? [tx / mtc, q.yTop + tdy / mtc, tz / mtc] : [0, q.yTop, 0];
  m += p.mTop; sx += p.mTop * top[0]; sy += p.mTop * top[1]; sz += p.mTop * top[2];
  return { m, x: sx / m, y: sy / m, z: sz / m, top };
}

// ── สถิตยศาสตร์ระนาบเต็มรูป (ไฟล์ 24 §24.12 · พอร์ตจาก arm_statics.py) ──
function solveLinear(A, b) {          // Gauss–Jordan + partial pivot
  const n = b.length, M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < n; c++) {
    let piv = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[piv][c])) piv = r;
    if (Math.abs(M[piv][c]) < 1e-12) throw new Error('ระบบสถิตยศาสตร์ไม่ determinate');
    [M[c], M[piv]] = [M[piv], M[c]];
    for (let r = 0; r < n; r++) if (r !== c) { const f = M[r][c] / M[c][c]; if (f) for (let k = c; k <= n; k++) M[r][k] -= f * M[c][k]; }
  }
  return M.map((r, i) => r[n] / r[i]);
}
export function statics(th, items, p, load = {}) {
  const ax = load.ax ?? 0, ex = load.ex ?? 0;   // แรงเฉื่อย −m·a ทุกวัตถุ (d'Alembert) · ชุดบนเยื้อง ex
  const n = p.n, q = pose(th, p), xp = q.xPin, yb = p.yBot, h = p.L * Math.sin(th * D2R);
  const ylev = Array.from({ length: n + 1 }, (_, k) => q.yBp + k * h), ytop = q.yTop;
  const bodies = ['armBL', 'armBR', ...Array.from({ length: n }, (_, k) => 'a' + k), ...Array.from({ length: n }, (_, k) => 'b' + k), 'armTL', 'armTR', 'plat'];
  const bi = Object.fromEntries(bodies.map((b, i) => [b, i])), N = 3 * bodies.length;
  const cols = [], A = Array.from({ length: N }, () => []), rhs = new Array(N).fill(0), above = {};
  const col = name => { cols.push(name); for (const r of A) r.push(0); return cols.length - 1; };
  const add = (body, c, fx, fy, px, py, s = 1) => { const r = 3 * bi[body]; A[r][c] += s * fx; A[r + 1][c] += s * fy; A[r + 2][c] += s * (px * fy - py * fx); };
  const joint = (name, below, ab, px, py) => {
    above[name] = ab; const cx = col(name + '.x'), cy = col(name + '.y');
    for (const [c, fx, fy] of [[cx, 1, 0], [cy, 0, 1]]) { add(ab, c, fx, fy, px, py, 1); if (below) add(below, c, fx, fy, px, py, -1); }
    return { name, cx, cy, px, py };
  };
  const J = [];
  J.push(joint('หมุดฐาน L', null, 'armBL', -p.x0, yb), joint('หมุดฐาน R', null, 'armBR', p.x0, yb));
  const gb = col('Ft ล่าง'); add('armBR', gb, 0, 1, 0, yb, 1); add('armBL', gb, 0, 1, 0, yb, -1);
  for (let k = 0; k <= n; k++) for (const [side, sx] of [['L', -1], ['R', 1]]) {
    const below = k === 0 ? 'armB' + side : (side === 'R' ? 'a' : 'b') + (k - 1);
    const ab = k === n ? 'armT' + side : (side === 'L' ? 'a' : 'b') + k;
    J.push(joint(`P${k}${side}`, below, ab, sx * xp, ylev[k]));
  }
  for (let k = 0; k < n; k++) J.push(joint(`C${k}`, 'b' + k, 'a' + k, 0, (ylev[k] + ylev[k + 1]) / 2));
  J.push(joint('แท่น L', 'armTL', 'plat', -p.x0, ytop), joint('แท่น R', 'armTR', 'plat', p.x0, ytop));
  const gt = col('Ft บน'); add('armTR', gt, 0, 1, 0, ytop, 1); add('armTL', gt, 0, 1, 0, ytop, -1);
  const mid = Math.floor(n / 2), ct = col('τ'); A[3 * bi['a' + mid] + 2][ct] += 1; A[3 * bi['b' + mid] + 2][ct] -= 1;
  if (cols.length !== N) throw new Error(`ตัวไม่รู้ ${cols.length} ≠ สมการ ${N}`);
  // มวล
  let mStack = 0, mAB = 0, mAT = 0, fB = 0, fT = 0;
  for (const it of items) { const m = partMass(it, p); if (it.grp === 'stack' && !it.servo) mStack += m; else if (it.grp === 'armBot') { mAB += m; fB += m * it.frac; } else if (it.grp === 'armTop') { mAT += m; fT += m * it.frac; } }
  fB /= mAB || 1; fT /= mAT || 1;
  const W = (body, mg, px, py) => { const r = 3 * bi[body], w = mg * G, fi = -mg * 1e-3 * ax; rhs[r + 1] += w; rhs[r + 2] += px * w; rhs[r] -= fi; rhs[r + 2] += py * fi; };
  const mLink = mStack / (2 * n);
  for (let k = 0; k < n; k++) { const yc = (ylev[k] + ylev[k + 1]) / 2; W('a' + k, mLink, 0, yc); W('b' + k, mLink, 0, yc); }
  W('a' + mid, p.mServo, 0, (ylev[mid] + ylev[mid + 1]) / 2);
  for (const [side, sx] of [['L', -1], ['R', 1]]) {
    W('armB' + side, mAB / 2, sx * (p.x0 + fB * (xp - p.x0)), yb + fB * (q.yBp - yb));
    W('armT' + side, mAT / 2, sx * (p.x0 + fT * (xp - p.x0)), ytop - fT * (ytop - ylev[n]));
  }
  W('plat', p.mTop, ex, ytop + 30);
  const x = solveLinear(A, rhs), tanA = Math.tan((p.alpha ?? 20) * D2R);
  const frB = Math.abs(x[gb]) * tanA, frT = Math.abs(x[gt]) * tanA;
  const joints = J.map(j => {
    const Fx = x[j.cx], Fy = x[j.cy]; let F = Math.hypot(Fx, Fy);
    if (j.name.startsWith('หมุดฐาน')) F = Math.hypot(F, frB); if (j.name.startsWith('แท่น')) F = Math.hypot(F, frT);
    const Fp = F / 2;
    return { ...j, Fx, Fy, F, Fp, shear: Fp / p.screwCoreA, bearing: Fp / (p.dScrew * p.t) };
  });
  const byName = Object.fromEntries(joints.map(j => [j.name, j]));
  const fOn = (body, jn) => { const j = byName[jn]; return above[jn] === body ? [j.Fx, j.Fy] : [-j.Fx, -j.Fy]; };
  const zPlain = p.t * p.w * p.w / 6, zBoss = p.t * (p.dBoss ** 3 - p.dHole ** 3) / (6 * p.dBoss);
  const links = [];
  for (let k = 0; k < n; k++) {
    const yc = (ylev[k] + ylev[k + 1]) / 2;
    for (const nm of ['a' + k, 'b' + k]) {
      const lo = nm[0] === 'a' ? 'L' : 'R', hi = nm[0] === 'a' ? 'R' : 'L'; let Mx = 0;
      for (const [jn, side, y] of [[`P${k}${lo}`, lo, ylev[k]], [`P${k + 1}${hi}`, hi, ylev[k + 1]]]) {
        const [fx, fy] = fOn(nm, jn), px = side === 'L' ? -xp : xp, mw = (mLink / 2) * G * (px / 2);
        Mx = Math.max(Mx, Math.abs(px * fy - (y - yc) * fx - mw));
      }
      links.push({ name: nm, stage: k, M: Mx, sPlain: Mx / 2 / zPlain, sBoss: Mx / 2 / zBoss });
    }
  }
  return { joints, links, tau: x[ct], FtBot: x[gb], FtTop: x[gt], FrBot: frB, FrTop: frT, ylev, xp, ytop };
}

// ── การเอียงที่ยอดชุดบน (ไฟล์ 24 §24.13) ──
export function tiltBudget(th, p) {
  const q = pose(th, p), H = q.H, Htip = H + p.topAbove, span = q.pinSpan, ph = q.ph * D2R, c = (p.dHole - p.dScrew) / 2;
  const inPlane = 2 * c / span * H * (p.n + 1) / 2, outPlane = 2 * c / p.track * H * (p.n + 1) / 2;
  const dy = p.A * Math.cos(ph) * (p.backlash / p.x0), gear = 2 * dy / span * Htip;
  const I = 2 * (2 * p.w * p.t) * (p.track / 2) ** 2, k = 0.15 * 3 * p.eFlex * I / H ** 3, elastic = p.mTop * 1e-3 * 1.0 / k;
  return { inPlane, outPlane, gear, elastic, k, I, clr: c, span, H, Htip };
}

// ── องศาหน้าขับ ↔ มุมก้าน (ψ = 2Δθ) ──
export function thAt0(p) { return p.thAtZero ?? thetaMin(p); }
export function thetaFromDeg(d, p) { return thAt0(p) + d / 2; }
export function degFromTheta(th, p) { return 2 * (th - thAt0(p)); }
export function usFromDeg(d, p) { return p.usZero + (p.liftInv ? -1 : 1) * d * p.usPerDeg; }
export function degFromUs(us, p) { return (us - p.usZero) / p.usPerDeg * (p.liftInv ? -1 : 1); }

// ── มวลและตำแหน่งชิ้นแขนทั้งหมด (พิกัดแขน) ที่มุม θ — ใช้ในแถบ "หุ่นทั้งคัน" ──
export function armPoints(th, items, p) {
  const q = pose(th, p), out = [];
  let mtc = 0, tx = 0, tz = 0, tdy = 0;
  for (const it of items) {
    const mm = partMass(it, p);
    if (it.grp === 'top') { mtc += mm; tx += mm * it.com[0]; tz += mm * it.com[2]; tdy += mm * it.dyTop; continue; }
    out.push({ m: mm, r: [it.com[0], it.grp === 'base' ? it.com[1] : yOf(it, q, p), it.com[2]] });
  }
  out.push({ m: p.mTop, r: mtc ? [tx / mtc, q.yTop + tdy / mtc, tz / mtc] : [0, q.yTop, 0] });
  return out;
}

// ── ข้อต่อ: นิยาม · มุมสัมพัทธ์ · ช่วงหมุน (ไฟล์ 24 §24.17) ──
/** มุมสัมบูรณ์ของแต่ละวัตถุ (องศา จากแนวนอน +x) */
export function bodyAngle(body, th, ph) {
  if (body === 'base' || body === 'plat') return 0;
  if (body === 'armBR') return ph; if (body === 'armBL') return 180 - ph;
  if (body === 'armTR') return -ph; if (body === 'armTL') return 180 + ph;
  return body[0] === 'a' ? th : 180 - th;
}
const BODY_TH = { base: 'ฐานแขน', plat: 'แท่นบน (ฐานกล้อง)', armBL: 'แขนเฟืองล่างซ้าย', armBR: 'แขนเฟืองล่างขวา', armTL: 'แขนเฟืองบนซ้าย', armTR: 'แขนเฟืองบนขวา' };
export function bodyName(b) { return BODY_TH[b] ?? `ก้านชั้น ${Number(b.slice(1)) + 1}${b[0] === 'a' ? 'a' : 'b'}`; }
export function jointDefs(p) {
  const n = p.n, mid = Math.floor(n / 2), out = [];
  for (const s of ['L', 'R']) out.push({ name: `หมุดฐาน ${s}`, below: 'base', above: 'armB' + s, kind: 'แกนเฟืองล่าง', hw: 'M3 ยาว ~102 mm ร่วม 2 เฟือง (CAD)' });
  for (let k = 0; k <= n; k++) for (const s of ['L', 'R']) {
    const below = k === 0 ? 'armB' + s : (s === 'R' ? 'a' : 'b') + (k - 1), above = k === n ? 'armT' + s : (s === 'L' ? 'a' : 'b') + k;
    out.push({ name: `P${k}${s}`, below, above, kind: k === 0 ? 'แขนเฟืองล่าง–ก้าน' : k === n ? 'ก้าน–แขนเฟืองบน' : 'ปลายก้าน–ปลายก้าน', hw: 'M3 × 2 (ระนาบหน้า/หลัง)' });
  }
  for (let k = 0; k < n; k++) out.push({ name: `C${k}`, below: 'b' + k, above: 'a' + k, kind: k === mid ? 'หมุดกลาง + เซอร์โว' : 'หมุดกลาง (boss Ø12)', hw: k === mid ? 'เพลา MG996R (ระนาบหลัง) + M3 (หน้า)' : 'M3 × 2' });
  for (const s of ['L', 'R']) out.push({ name: `แท่น ${s}`, below: 'armT' + s, above: 'plat', kind: 'แกนเฟืองบน', hw: 'M3 ยาว ~102 mm ร่วม 2 เฟือง (CAD)' });
  return out;
}
export function relAngle(j, th, p) {
  const ph = phiOf(th, p); let d = bodyAngle(j.above, th, ph) - bodyAngle(j.below, th, ph);
  d = ((d % 360) + 540) % 360 - 180; return d;
}
/** กวาดทั้งช่วง: มุมหมุนรวม/เที่ยว · ระยะเสียดสีที่ผิวสกรู · แรงสูงสุดและมุมที่เกิด */
export function jointSweep(items, p, load = {}, thMax = p.thMax ?? TH0, N = 40) {
  const defs = jointDefs(p), t0 = thetaMin(p), acc = defs.map(() => ({ rot: 0, Fmax: 0, thF: t0, prev: null }));
  for (let i = 0; i <= N; i++) {
    const th = t0 + (thMax - t0) * i / N; let st = null; try { st = statics(th, items, p, load); } catch {}
    defs.forEach((j, k) => {
      const a = relAngle(j, th, p), A = acc[k];
      if (A.prev != null) { let d = a - A.prev; d = ((d % 360) + 540) % 360 - 180; A.rot += Math.abs(d); }
      A.prev = a;
      const F = st ? st.joints.find(x => x.name === j.name)?.F ?? 0 : 0; if (F > A.Fmax) { A.Fmax = F; A.thF = th; }
    });
  }
  return defs.map((j, k) => ({ ...j, rot: acc[k].rot, slide: (p.dScrew / 2) * acc[k].rot * D2R, Fmax: acc[k].Fmax, thF: acc[k].thF }));
}

// ── เฟืองซิงก์ (ไฟล์ 24 §24.16) ──
const LEWIS = [[12, .245], [13, .261], [14, .277], [15, .290], [16, .296], [17, .303], [18, .309], [19, .314], [20, .322], [21, .328], [22, .331], [24, .337], [26, .346], [28, .353], [30, .359], [34, .371], [38, .384], [43, .397], [50, .409], [60, .422], [75, .435], [100, .447], [150, .460], [300, .472]];
/** ตัวประกอบรูปฟัน Lewis (α 20° ฟันเต็ม · Shigley ตาราง 14-2) */
export function lewisY(z) {
  if (z <= LEWIS[0][0]) return LEWIS[0][1]; if (z >= 300) return LEWIS.at(-1)[1];
  for (let i = 1; i < LEWIS.length; i++) if (z <= LEWIS[i][0]) { const [z0, y0] = LEWIS[i - 1], [z1, y1] = LEWIS[i]; return y0 + (y1 - y0) * (z - z0) / (z1 - z0); }
}
export function gearGeom(p, thMax = p.thMax ?? TH0) {
  const m = p.gearM, z = p.gearZ, a = p.alpha * D2R, r = m * z / 2, ra = r + m, rf = r - 1.25 * m, rb = r * Math.cos(a);
  const pitch = Math.PI * m, cd = 2 * p.x0, aw = Math.acos(Math.min(1, 2 * rb / cd));
  const eps = (2 * Math.sqrt(Math.max(0, ra * ra - rb * rb)) - cd * Math.sin(aw)) / (pitch * Math.cos(a));
  const pa = 360 / z, phMin = phiOf(thetaMin(p), p), phMax = phiOf(thMax, p), dPh = Math.abs(phMax - phMin);
  const kAt = ph => (180 - TOOTH0 - ph) / pa;                   // ซี่ที่อยู่ตรงจุดขบ (เฟืองล่างขวา)
  const kExt = kAt(phMax), kFold = kAt(phMin);
  return { m, z, r, d: 2 * r, ra, rf, rb, pitch, cd, cdNom: m * z, aw: aw / D2R, eps, zMin: 2 / Math.sin(a) ** 2, pa, phMin, phMax, dPh,
    teethPassed: dPh / pa, arc: r * dPh * D2R, kExt, kFold, marginExt: (kExt + 0.5) * pa, marginFold: (p.gearTeeth - 1 - kFold + 0.5) * pa, Y: lewisY(z) };
}
/** แรงและความเค้นฟันจากแรงสัมผัสรวม Ft (ทุกคู่ที่ปลายนั้นรวมกัน) */
export function gearCheck(Ft, p) {
  const g = gearGeom(p), F = Math.abs(Ft) * p.gearShare / p.gearPairs, a = p.alpha * D2R;
  const sL = F / (p.gearB * g.m * g.Y);
  const ZE = Math.sqrt(p.eFlex / (2 * Math.PI * (1 - p.nu ** 2))), ZH = Math.sqrt(2 / (Math.cos(a) ** 2 * Math.tan(a)));
  const sH = ZE * ZH * Math.sqrt(F / (p.gearB * g.d) * 2);       // u = 1
  return { F, Fr: F * Math.tan(a), Fn: F / Math.cos(a), T: Math.abs(Ft) * g.r, sL, sfL: sL > 0 ? p.sigmaAllow / sL : Infinity, ZE, ZH, sH };
}
/** มุมกลางฟันแต่ละซี่ (องศา) สำหรับวาด · ล่างขวา/ล่างซ้าย/บนขวา/บนซ้าย · เฟส CAD */
export function gearTeethAngles(which, ph, p) {
  const pa = 360 / p.gearZ, out = [];
  for (let k = 0; k < p.gearTeeth; k++) out.push(
    which === 'BR' ? ph + TOOTH0 + k * pa : which === 'BL' ? 180 - (ph + TOOTH0 + k * pa) + pa / 2
      : which === 'TR' ? -(ph + TOOTH0 + k * pa) + pa / 2 : 180 + ph + TOOTH0 + k * pa);
  return out;
}
