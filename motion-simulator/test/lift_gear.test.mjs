import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LIFT_DEFAULTS as P0, TH0, thetaMin, buildMassModel, statics, gearGeom, gearCheck, gearTeethAngles, lewisY, jointSweep, jointDefs } from '../js/lift.mjs';
const close = (a, e, tol) => assert.ok(Math.abs(a - e) <= tol, `${a} != ${e} ±${tol}`);
const P = { ...P0, thMax: TH0 };
const items = buildMassModel(JSON.parse(fs.readFileSync(new URL('../assets/arm-parts.json', import.meta.url))));
const norm = a => ((a % 360) + 360) % 360;
// ค่าอ้างอิง: 08_การคำนวณ/scripts_24/arm_gear.py + arm_statics.py (a_x) · ไฟล์ 24 §24.16–24.17
test('เฟือง: รูปทรงจาก CAD', () => {
  const g = gearGeom(P);
  close(g.d, 20, 1e-9); close(g.cd, g.cdNom, 1e-9); close(g.ra, P.gearRaCad, 0.02); close(g.rf, P.gearRfCad, 0.1);
  close(g.eps, 1.50, 0.01); close(g.dPh, 70.07, 0.05); close(g.teethPassed, 3.11, 0.01); close(lewisY(16), 0.296, 1e-9);
  assert.ok(g.marginExt > 20 && g.kExt > 0);
});
test('เฟือง: เฟสฟันตรงหน้าตัด STL (ท่า φ 77.2°)', () => {
  const near = (list, a) => Math.min(...list.map(x => Math.abs(((norm(x) - a + 540) % 360) - 180)));
  for (const a of [167.2, 189.8, 347.2]) assert.ok(near(gearTeethAngles('BR', 77.21, P), a) < 1.5, `BR ${a}`);
  for (const a of [24.2, 181.5, 339.0]) assert.ok(near(gearTeethAngles('BL', 77.21, P), a) < 1.5, `BL ${a}`);
  for (const a of [204.0, 2.0]) assert.ok(near(gearTeethAngles('TR', 77.21, P), a) < 1.5, `TR ${a}`);
  for (const a of [347.2, 9.8, 167.2]) assert.ok(near(gearTeethAngles('TL', 77.21, P), a) < 2.5, `TL ${a}`);
});
test('แรงด้านข้าง: τ ไม่เปลี่ยน · ฐานรับแรงเฉื่อยครบ · Ft ตรง Python', () => {
  const s0 = statics(TH0, items, P), s = statics(TH0, items, P, { ax: 3 });
  close(s.tau, s0.tau, 1e-6); close(s0.FtBot, 0, 1e-6);
  close(s.FtBot, 11.30, 0.05); close(s.FtTop, 0.33, 0.05);
  const sf = statics(thetaMin(P), items, P, { ax: 3 }); close(sf.FtBot, 3.07, 0.05);
  const fx = s.joints.filter(j => j.name.startsWith('หมุดฐาน')).reduce((a, j) => a + j.Fx, 0);
  let m = P.mTop + P.mServo; for (const it of items) if (['stack', 'armBot', 'armTop'].includes(it.grp) && !it.servo) m += it.vol * 1e-3 * P.rho * P.infill;
  close(fx, m * 1e-3 * 3, 0.01);   // Σ แรงฐานแนว x = Σm·a (แรงเฉื่อย −m·a)
  const ck = gearCheck(s.FtBot, P); close(ck.F, 5.65, 0.03); close(ck.sL, 0.611, 0.005);
});
test('ข้อต่อ: มุมหมุนต่อเที่ยว', () => {
  const js = jointSweep(items, P, {}, TH0); assert.equal(js.length, jointDefs(P).length);
  const r = Object.fromEntries(js.map(j => [j.name, j.rot])), dth = TH0 - thetaMin(P), dph = gearGeom(P).dPh;
  close(r['C0'], 2 * dth, 0.1); close(r['P1L'], 2 * dth, 0.1); close(r['P0R'], dth + dph, 0.1); close(r['หมุดฐาน L'], dph, 0.1);
});
