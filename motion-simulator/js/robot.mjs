// หุ่นทั้งคัน: CoG · ฐานรองรับ · การพลิก · แรงกดล้อ — พอร์ตจาก 08_การคำนวณ/scripts_25/robot_cog.py (ไฟล์ 25)
import { armPoints } from './lift.mjs?v=20261003k';

export const T_ARM = [[-1.0, 0.0, 0.0, 145.1], [0.0, 0.0, 1.0, -37.7], [0.0, 1.0, 0.0, 43.1], [0.0, 0.0, 0.0, 1.0]];   // arm assembly.stl → Assam3 (ไฟล์ 24 §24.15 · เลนส์หัน +x)
export const G = 9.81;
export const ROBOT_DEFAULTS = Object.freeze({
  zGround: 10.9, mu: 0.7, guardSF: 2.5,
  caster: [167.5, 102.5], casterMode: 'two',   // 'one' = ตาม Asembly2 · 'two' = สมมาตร [สมมติ] · ตำแหน่งแก้ได้
  wheelL: [37.1, -109.39], wheelR: [37.1, 134.24], yMid: 12.9,
});
// งบมวล v2 (ไฟล์ 25 §25.8 · scripts_25/mass_budget.py — 3 ต.ค. 2026 รอบเจ็ด): [key, ชื่อ, มวล g, ตำแหน่ง | key CAD | 'caster' | 'caster2', ที่มา]
// ~~ชิ้นพิมพ์ = CAD × PLA+ × infill 0.496 ปรับให้รวม 3,000 g~~ superseded → มวล slicer รายชิ้น
export const EXTRA_ITEMS = Object.freeze([
  ['lower', 'ตัวถังล่าง', 493.81, 'lower', 'slicer'], ['upper', 'ชั้นบน', 286.58, 'upper', 'slicer'],
  ['topplate', 'แผ่นปิดบนครึ่งวงกลม', 93.92, 'topplate', 'slicer'], ['lid', 'ฝา lid', 52.86, 'lid', 'slicer'],
  ['bin', 'ถังขยะ', 49.95, 'bin', 'slicer'], ['dustcan', 'dust can', 39.48, 'dustcan', 'slicer'],
  ['topcover', 'ฝาปิดด้านบน (เพลต 6)', 132.54, [145, 12.9, 145], 'slicer · ตำแหน่งสมมติ'], ['misc', 'ชิ้นเล็กขายึดมอเตอร์', 3.3, 'misc', 'CAD × 0.5'],
  ['bat', 'แบต GNB 4S 2200', 231, [145, 73, 60], 'สเปก · ตำแหน่งสมมติ'],
  ['motL', 'มอเตอร์ขับ JGB37-520 ซ้าย', 165, 'motL', 'ร้านค้า 158–170'], ['motR', 'มอเตอร์ขับ JGB37-520 ขวา', 165, 'motR', 'ร้านค้า 158–170'],
  ['brkL', 'ขายึดมอเตอร์ ซ้าย', 20, 'motL', 'ประมาณการ'], ['brkR', 'ขายึดมอเตอร์ ขวา', 20, 'motR', 'ประมาณการ'],
  ['wheelL', 'ล้อ (ยาง+ดุม) ซ้าย', 70, 'tyreL', 'ประมาณการ · ต้องชั่ง'], ['wheelR', 'ล้อ (ยาง+ดุม) ขวา', 70, 'tyreR', 'ประมาณการ · ต้องชั่ง'],
  ['casterA', 'ล้อหมุนอิสระ 1', 20, 'caster', 'ประมาณการ · C59'], ['casterB', 'ล้อหมุนอิสระ 2', 20, 'caster2', 'ประมาณการ · เฉพาะโหมด 2 ตัว'],
  ['blower', 'Blower BA10033B12U', 180, [0, 13, 118], 'สเปก AVC 180 g · ตำแหน่งประมาณการ'],
  ['bmotor', 'มอเตอร์แปรง JGB37-520 6 V', 150, [242, 108, 40], 'ร้านค้า 144–164'], ['roller', 'แปรงลูกกลิ้ง', 40, [243, -15, 47], 'ประมาณการ'],
  ['pi', 'Pi 5 + Active Cooler', 80, [145, 73, 110], 'ร้านค้า 46–62 + 29–50'], ['esp', 'ESP32-S3 + จอ GC9A01', 25, [237.8, 12.9, 112], 'system_architecture'],
  ['ens', 'ENS160 + AHT21', 3, [145, 73, 120], 'ประมาณการ'], ['buck', 'Buck ×4 + DRV8871 ×3', 115, [237, 60, 60], 'ประมาณการ'],
  ['wire', 'สายไฟ XT60 ฟิวส์ สวิตช์', 100, [110, 13, 80], 'ประมาณการ'], ['screw', 'สกรู น็อต แทรกเกลียว', 80, [130, 13, 80], 'ประมาณการ'],
]);

export function transformArm(r) {
  const T = T_ARM; return [0, 1, 2].map(i => T[i][0] * r[0] + T[i][1] * r[1] + T[i][2] * r[2] + T[i][3]);
}
/** รายการมวลตัวหุ่น (ไม่รวมแขน) · cad = robot-parts.json (ใช้ตำแหน่ง) · extra = { key: {m, r} } override */
export function robotItems(cad, p, extra = {}) {
  const byKey = Object.fromEntries(cad.map(c => [c.key, c])), list = [];
  for (const [k, name, m, pos, src] of EXTRA_ITEMS) {
    if (pos === 'caster2' && p.casterMode !== 'two') continue;
    const o = extra[k] || {};
    const r = o.r || (pos === 'caster' ? [p.caster[0], p.caster[1], 20] : pos === 'caster2' ? [p.caster[0], 2 * p.yMid - p.caster[1], 20] : typeof pos === 'string' ? byKey[pos].com_mm : pos);
    list.push({ key: k, name, m: o.m ?? m, r, src, cad: src.startsWith('slicer') });
  }
  return list;
}
export function robotCog(th, cad, armItems, liftP, p, extra = {}) {
  const list = robotItems(cad, p, extra), arm = armPoints(th, armItems, liftP).map(a => ({ m: a.m, r: transformArm(a.r) }));
  let M = 0; const s = [0, 0, 0];
  for (const it of [...list, ...arm]) { M += it.m; for (let i = 0; i < 3; i++) s[i] += it.m * it.r[i]; }
  const mArm = arm.reduce((a, b) => a + b.m, 0);
  return { M, r: s.map(v => v / M), mArm, list, arm };
}
export function supportPoints(p) {
  const pts = [p.wheelL, p.wheelR, p.caster];
  if (p.casterMode === 'two') pts.push([p.caster[0], 2 * p.yMid - p.caster[1]]);
  return pts;
}
export function hull(pts) {
  const c = pts.reduce((a, q) => [a[0] + q[0] / pts.length, a[1] + q[1] / pts.length], [0, 0]);
  return [...pts].sort((a, b) => Math.atan2(a[1] - c[1], a[0] - c[0]) - Math.atan2(b[1] - c[1], b[0] - c[0]));
}
export function stability(r, p) {
  const poly = hull(supportPoints(p)), h = r[2] - p.zGround, edges = [];
  let inside = true;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length], ex = b[0] - a[0], ey = b[1] - a[1], L = Math.hypot(ex, ey);
    const n = [ey / L, -ex / L], d = -((r[0] - a[0]) * n[0] + (r[1] - a[1]) * n[1]);
    if (d < 0) inside = false;
    edges.push({ a, b, n, d, tipDeg: Math.atan2(d, h) * 180 / Math.PI, aTip: G * d / h });
  }
  const crit = edges.reduce((x, y) => y.aTip < x.aTip ? y : x);
  return { poly, h, inside, edges, crit };
}
/** แรงกดแต่ละจุด: 3 จุด แก้ตรง · 4 จุด minimum-norm x = Aᵀ(AAᵀ)⁻¹b */
export function contactLoads(M, r, pts) {
  const W = M * G / 1000, A = [pts.map(() => 1), pts.map(q => q[0]), pts.map(q => q[1])], b = [W, W * r[0], W * r[1]];
  const AAt = [0, 1, 2].map(i => [0, 1, 2].map(j => A[i].reduce((s, _, k) => s + A[i][k] * A[j][k], 0)));
  const inv3 = m => { const [a, b_, c] = m[0], [d, e, f] = m[1], [g, h, i] = m[2], D = a * (e * i - f * h) - b_ * (d * i - f * g) + c * (d * h - e * g);
    return [[e * i - f * h, c * h - b_ * i, b_ * f - c * e], [f * g - d * i, a * i - c * g, c * d - a * f], [d * h - e * g, b_ * g - a * h, a * e - b_ * d]].map(r_ => r_.map(v => v / D)); };
  const y = inv3(AAt).map(row => row.reduce((s, v, k) => s + v * b[k], 0));
  return pts.map((_, k) => A[0][k] * y[0] + A[1][k] * y[1] + A[2][k] * y[2]);
}
/** พื้นเอียง θs + ความเร่ง a ในทิศ dir (หน่วยเวกเตอร์บนพื้น) → CoG เลื่อนเทียบเท่า δ = h(tan θs + a/g) · พลิกถ้า δ ≥ d ของขอบทิศนั้น */
export function tipCheck(st, dir, slopeDeg, a) {
  const shift = st.h * (Math.tan(slopeDeg * Math.PI / 180) + a / G);
  const proj = [dir[0] * shift, dir[1] * shift];
  let worst = Infinity;
  for (const e of st.edges) { const toward = proj[0] * e.n[0] + proj[1] * e.n[1]; if (toward > 0) worst = Math.min(worst, e.d - toward); }
  return { shift, proj, margin: worst, tips: worst < 0 };
}
