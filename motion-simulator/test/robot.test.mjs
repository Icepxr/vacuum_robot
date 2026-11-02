import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LIFT_DEFAULTS, TH0, buildMassModel } from '../js/lift.mjs';
import { ROBOT_DEFAULTS as R, robotCog, stability, contactLoads, supportPoints, tipCheck } from '../js/robot.mjs';
const close = (a, e, tol) => assert.ok(Math.abs(a - e) <= tol, `${a} != ${e} ±${tol}`);
const cad = JSON.parse(fs.readFileSync(new URL('../assets/robot-parts.json', import.meta.url)));
const items = buildMassModel(JSON.parse(fs.readFileSync(new URL('../assets/arm-parts.json', import.meta.url))));
const LP = LIFT_DEFAULTS;
// ค่าอ้างอิง: 08_การคำนวณ/scripts_25/robot_cog.py + mass_budget.py (ไฟล์ 25 §25.8 งบมวล v2)
test('งบมวล v2: รวม 3,270 g และ CoG ตรงกับไฟล์ 25', () => {
  const f = robotCog(6.21, cad, items, LP, R), e = robotCog(TH0, cad, items, LP, R);
  close(e.M, 3270.1, 0.5); close(e.mArm, 563.7, 0.5);
  close(f.r[0], 114.07, 0.1); close(f.r[1], 11.35, 0.1); close(f.r[2], 84.95, 0.1); close(e.r[2], 121.67, 0.1);
  close(robotCog(TH0, cad, items, LP, { ...R, casterMode: 'one' }).M, 3250.1, 0.5);
});
test('ฐานรองรับ: 1 caster ล้มเอง · 2 caster a_พลิก 4.73', () => {
  const e = robotCog(TH0, cad, items, LP, R);
  const e1 = robotCog(TH0, cad, items, LP, { ...R, casterMode: 'one' }), one = stability(e1.r, { ...R, casterMode: 'one' });
  close(one.crit.d, -1.71, 0.05); assert.equal(one.inside, false);
  const two = stability(e.r, R); close(two.crit.aTip, 4.73, 0.02); close(two.h, 110.77, 0.1);
  const N = contactLoads(e.M, e.r, supportPoints(R)); close(N[0] + N[1], 13.14, 0.05); close(N.reduce((a, b) => a + b, 0), 32.08, 0.05);
  const N1 = contactLoads(e1.M, e1.r, supportPoints({ ...R, casterMode: 'one' })); close(N1[1], -0.43, 0.05);
  assert.equal(tipCheck(two, [1, 0], 0, 4.6).tips, false); assert.equal(tipCheck(two, [1, 0], 0, 4.9).tips, true);
});
