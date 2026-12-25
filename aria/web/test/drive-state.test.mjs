import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.matchMedia ??= () => ({ matches: false, addEventListener() {} });
const { driveState, FRESH_MS } = await import('../js/drive-state.js');
const now = Date.parse('2026-12-25T05:00:00Z'), dev = (ago, x = {}) => ({ last_seen_at: new Date(now - ago).toISOString(), cam_ok: true, warn: '', ...x });

test('พร้อมขับเฉพาะเมื่อสัญญาณสด', () => {
  assert.equal(driveState(dev(20_000), now).key, 'ready');
  assert.equal(driveState(dev(FRESH_MS + 1), now).key, 'off');
  assert.equal(driveState({ last_seen_at: null }, now).key, 'off');
  assert.equal(driveState(undefined, now).key, 'off');
});
test('เปิดอยู่แต่ขับไม่ได้ต้องไม่ขึ้นพร้อม', () => {
  assert.equal(driveState(dev(5000, { warn: 'NOESP' }), now).key, 'warn');
  assert.equal(driveState(dev(5000, { cam_ok: null }), now).key, 'warn');
  assert.equal(driveState(dev(5000, { cam_ok: false, warn: 'NOCAM' }), now).key, 'warn');
});
test('นาฬิกาเครื่องช้ากว่าจริงมาก ต้องไม่ขึ้นพร้อมจากเวลาในอนาคต', () => {
  assert.equal(driveState(dev(-600_000), now).key, 'off');
  assert.equal(driveState(dev(-5_000), now).key, 'ready');
});
test('นาฬิกาเครื่องช้า/เร็ว: เห็นเวลาขยับ = เปิดอยู่ · หยุดขยับแล้วต้องดับ', () => {
  assert.equal(driveState(dev(600_000), now, now - 10_000).key, 'ready');
  assert.equal(driveState(dev(600_000), now, now - FRESH_MS - 1).key, 'off');
  assert.equal(driveState(dev(0), now, now, true).key, 'unknown');
});
