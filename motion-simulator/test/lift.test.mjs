import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LIFT_DEFAULTS as P, TH0, phiOf, thetaMin, pose, buildMassModel, servoTorque, groupMasses, linkStress, wander, KGFCM } from '../js/lift.mjs';
const close = (a, e, tol) => assert.ok(Math.abs(a - e) <= tol, `${a} != ${e} ±${tol}`);
const parts = JSON.parse(fs.readFileSync(new URL('../assets/arm-parts.json', import.meta.url)));
const items = buildMassModel(parts);

// ค่าอ้างอิงจาก 08_การคำนวณ/scripts_24/arm_scissor.py (ไฟล์ 24)
test('เรขาคณิตตรงกับไฟล์ 24', () => {
  close(TH0, 67.12, 0.01); close(phiOf(TH0, P), 77.21, 0.02); close(thetaMin(P), 6.21, 0.01);
  close(pose(TH0, P).H, 328.2, 0.1); close(pose(thetaMin(P), P).H, 39.2, 0.1); close(pose(TH0, P).total, 461.7, 0.1);
});
test('มวลและแรงบิดตรงกับไฟล์ 24', () => {
  const g = groupMasses(items, P);
  // PETG 1.27 × infill 0.935 · ชุดบน 305.8 g (3 ต.ค. รอบเจ็ด — เดิม PLA+ 227.9 g / 654 N·mm)
  close(g.stack + g.armBot + g.armTop, 222.0, 0.3);
  close(servoTorque(thetaMin(P), items, P), 730, 2);
  close(servoTorque(TH0, items, P), 261, 2);
  close(servoTorque(thetaMin(P), items, P, 95), 359, 2);
  close(servoTorque(thetaMin(P), items, { ...P, eta: 0.65 }) / KGFCM, 11.45, 0.05);
});
test('ความเค้นก้านและการแกว่ง', () => {
  const s = linkStress(659, P); close(s.sPlain, 5.72, 0.05); close(s.zBoss, 126.7, 0.1);
  const w = wander(TH0, P); close(w.inPlane, 6.9, 0.05); close(w.outPlane, 2.9, 0.05);
});
