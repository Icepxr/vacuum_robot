// ตรวจความครบของข้อมูลผังลำดับการทำงาน (js/flow-data.mjs)
import test from 'node:test';
import assert from 'node:assert/strict';
import { FLOWS, STATUS, TIMINGS, STALE, OPEN } from '../js/flow-data.mjs';

test('มีผัง 1 (ครบเส้น) และผัง 2 (ตัวหุ่นในสนาม)', () => {
  assert.ok(FLOWS.some((f) => f.group === '1'));
  assert.ok(FLOWS.filter((f) => f.group === '2').length >= 1);
  assert.equal(new Set(FLOWS.map((f) => f.key)).size, FLOWS.length);
});

for (const f of FLOWS) {
  test(`ผัง ${f.key}: ขั้น/เส้นถูกต้อง`, () => {
    const ids = new Set();
    const cells = new Set();
    for (const s of f.steps) {
      assert.ok(!ids.has(s.id), `id ซ้ำ ${s.id}`); ids.add(s.id);
      assert.ok(s.lane >= 0 && s.lane < f.lanes.length, `${s.id} เลนเกิน`);
      assert.ok(Number.isInteger(s.row) && s.row >= 0, `${s.id} แถวผิด`);
      const cell = `${s.lane}:${s.row}`;
      assert.ok(!cells.has(cell), `${s.id} ทับช่อง ${cell}`); cells.add(cell);
      assert.ok(STATUS[s.status], `${s.id} สถานะไม่รู้จัก`);
      assert.ok(s.title && (s.src || []).length > 0, `${s.id} ต้องมีชื่อและที่มา`);
    }
    for (const e of f.edges) {
      assert.ok(ids.has(e.from) && ids.has(e.to), `เส้น ${e.from}→${e.to} ชี้ขั้นที่ไม่มี`);
      assert.ok(!e.kind || ['main', 'alt', 'fault', 'loop'].includes(e.kind));
    }
    const linked = new Set(f.edges.flatMap((e) => [e.from, e.to]));
    for (const id of ids) assert.ok(linked.has(id), `${id} ไม่มีเส้นเชื่อม`);
  });
}

test('ตารางประกอบไม่ว่าง', () => {
  assert.ok(TIMINGS.length && STALE.length && OPEN.length);
  for (const t of TIMINGS) assert.equal(t.length, 4);
});
