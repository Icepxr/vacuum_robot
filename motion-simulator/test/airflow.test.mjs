import test from 'node:test';
import assert from 'node:assert/strict';
import { AIR_DEFAULTS, solveOperatingPoint, terminalVelocity, fanDp } from '../js/airflow.mjs';
import { BLOWER_SPEC, BLOWER_CURVE, CFM_TO_M3S, MMH2O_TO_PA } from '../js/blower.mjs';

const close = (a, e, tol) => assert.ok(Math.abs(a - e) <= tol, `${a} != ${e} ±${tol}`);

// Historical model remains reproducible when its inputs are explicitly selected.
const historical = { curve: 'lin', pMaxPa: 486.2 * (4200 / 4500) ** 2 };
test('กรณีเดิมตรวจย้อนกลับได้เมื่อระบุเส้นตรงและความดันเทียบเคียงเดิม', () => {
  const r = solveOperatingPoint(historical);
  close(r.q * 1e3, 13.23, 0.01);
  close(r.dpFan, 117, 1);
  close(r.v.channel, 10.6, 0.05);
  close(r.v.slot, 1.69, 0.01);
  close(r.v.hole, 2.6, 0.05);
});

test('R2 ซีลขอบ 3 mm และไส้กรอง', () => {
  close(solveOperatingPoint({ ...historical, edgeFrontMm: 3, edgeRearMm: 3 }).q * 1e3, 11.72, 0.01);
  close(solveOperatingPoint({ ...historical, filterPaAt10: 100 }).q * 1e3, 10.52, 0.01);
  close(solveOperatingPoint({ ...historical, curve: 'quad' }).q * 1e3, 14.79, 0.01);
});

test('สเปก AVC: แปลงความดันและปลายกราฟที่ Q = 0 / Qfree', () => {
  assert.equal(AIR_DEFAULTS.curve, 'catalog');
  close(AIR_DEFAULTS.pMaxPa, 50.61 * 9.80665, 1e-9);
  close(fanDp(0, AIR_DEFAULTS), AIR_DEFAULTS.pMaxPa, 1e-9);
  close(fanDp(38.68 * CFM_TO_M3S, AIR_DEFAULTS), 0, 1e-9);
  close(fanDp(50 * CFM_TO_M3S, AIR_DEFAULTS), 0, 1e-9);
  close(terminalVelocity(5), 12.4, 0.05);
  close(terminalVelocity(3), 9.6, 0.05);
});

test('กราฟ U interpolate ระหว่างจุดจริงที่อ่านจากกราฟ ไม่ใช่เส้นตรงระหว่างปลาย', () => {
  // 33 CFM lies midway between 32 CFM / 21.7 mmH2O and 34 CFM / 16.6 mmH2O.
  close(fanDp(33 * CFM_TO_M3S, AIR_DEFAULTS), 19.15 * MMH2O_TO_PA, 1e-9);
  assert.notEqual(fanDp(33 * CFM_TO_M3S, AIR_DEFAULTS), fanDp(33 * CFM_TO_M3S, { ...AIR_DEFAULTS, curve: 'lin' }));
  for (let i = 1; i < BLOWER_CURVE.length; i++) {
    assert.ok(BLOWER_CURVE[i][0] > BLOWER_CURVE[i - 1][0]);
    assert.ok(BLOWER_CURVE[i][1] <= BLOWER_CURVE[i - 1][1]);
  }
});

test('กราฟอ้างอิงรองรับการปรับปลายกราฟและความต้านที่เพิ่มขึ้น', () => {
  const scaled = { ...AIR_DEFAULTS, qFreeCfm: 2 * BLOWER_SPEC.qFreeCfm, pMaxPa: 2 * BLOWER_SPEC.pMaxPa };
  close(fanDp(66 * CFM_TO_M3S, scaled), 2 * 19.15 * MMH2O_TO_PA, 1e-9);
  const r = solveOperatingPoint();
  assert.ok(r.q * 1e3 > 15.9 && r.q * 1e3 < 16.0);
  assert.ok(solveOperatingPoint({ filterPaAt10: 100 }).q < r.q);
  assert.ok(solveOperatingPoint({ edgeFrontMm: 3, edgeRearMm: 3 }).q < r.q);
  assert.throws(() => solveOperatingPoint({ curve: 'unknown' }), /curve/);
});

test('จุดทำงานสมดุล: ΔP blower = ผลรวมการสูญเสีย', () => {
  const r = solveOperatingPoint({ pMaxPa: 300, filterPaAt10: 50 });
  const t = r.terms;
  close(r.dpFan, t.inlet + t.chEntry + t.chFriction + t.dump + t.hole + t.filter, 0.01);
});

import { debrisProps, debrisFate } from '../js/airflow.mjs';

test('เศษ: v_t ตรงกับไฟล์ 22 §22.11', () => {
  close(debrisProps({ shape: 'sphere', sizeMm: 5, cd: 0.44 }).vt, 12.39, 0.01);
  close(debrisProps({ shape: 'cube', sizeMm: 5, cd: 0.8 }).vt, 11.26, 0.01);
  close(debrisProps({ shape: 'cube', sizeMm: 5, cd: 1.05 }).vt, 9.83, 0.01);
  close(debrisProps({ shape: 'sphere', sizeMm: 3, cd: 0.44 }).vt, terminalVelocity(3), 1e-9);
});

test('ลูกบาศก์ 5 mm ค่าเริ่มต้น: ค้างที่ทางเข้า (ตรงกับอาการจริง)', () => {
  const f = debrisFate(solveOperatingPoint(), {});
  assert.equal(f.entry, false);
  close(f.hThrowMm, 9.4, 0.1);   // แปรง 200 rpm บนราง 6 V (C56) — ยังต่ำกว่าขั้น 15 mm
  close(f.rpmNeeded, 252, 1);
  assert.equal(f.channel, true);   // ถ้าเข้าได้ ช่องตรงลากไถลไปได้
  const fast = debrisFate(solveOperatingPoint(), { brushRpm: 260 });
  assert.equal(fast.entryByBrush, true);
});
