import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LIFT_DEFAULTS as P, TH0, thetaMin, buildMassModel, servoTorque, groupMasses, statics, cog, tiltBudget, thetaFromDeg, degFromTheta, usFromDeg, degFromUs } from '../js/lift.mjs';
const close = (a, e, tol) => assert.ok(Math.abs(a - e) <= tol, `${a} != ${e} ±${tol}`);
const items = buildMassModel(JSON.parse(fs.readFileSync(new URL('../assets/arm-parts.json', import.meta.url))));
const tMin = thetaMin(P);
// ค่าอ้างอิง: 08_การคำนวณ/scripts_24/arm_statics.py (PETG × 0.935 · ชุดบน 305.8 g · ไฟล์ 24 §24.18)
test('PETG: มวลกลไกและแรงบิด', () => {
  const g = groupMasses(items, P); close(g.stack + g.armBot + g.armTop, 222.0, 0.3);
  close(servoTorque(tMin, items, P), 730, 2);
});
test('สถิตยศาสตร์: τ ตรงงานเสมือน · แรงหมุดท่าพับ', () => {
  const s = statics(tMin, items, P);
  close(s.tau, 731, 2); close(s.tau, servoTorque(tMin, items, P), 4);
  const j = Object.fromEntries(s.joints.map(x => [x.name, x]));
  close(j['C0'].F, 83.94, 0.3); close(j['P1L'].F, 63.75, 0.3); close(j['หมุดฐาน L'].Fy, 2.59, 0.02);
  close(j['C0'].bearing, 2.59, 0.02);
  close(Math.max(...s.links.map(l => l.M)), 423, 2);
  close(s.FtBot, 0, 1e-6);
});
test('CoG และการเอียง', () => {
  close(cog(tMin, items, P).y, 68.9, 0.2); close(cog(TH0, items, P).y, 281.9, 0.2); close(cog(TH0, items, P).m, 563.7, 1);
  const t = tiltBudget(TH0, P); close(t.inPlane, 6.90, 0.03); close(t.gear, 3.93, 0.03); close(t.outPlane, 2.93, 0.03);
});

test('องศาหน้าขับ ↔ θ ↔ µs (ψ = 2Δθ · drive.js C48/C49)', () => {
  close(thetaFromDeg(0, P), tMin, 1e-9);
  close(degFromTheta(TH0, P), 121.8, 0.05);                 // ยืดสุดต้องหมุน 121.8°
  close(usFromDeg(121.8, P), 2500 - 121.8 * 2000 / 180, 1e-6);   // = 1146.7 µs (พัลส์สั้น = ขึ้น)
  close(degFromUs(usFromDeg(37.5, P), P), 37.5, 1e-9);
  close(thetaFromDeg(degFromTheta(40, P), P), 40, 1e-9);
});
