import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, existsSync, readdirSync } from 'node:fs';
globalThis.matchMedia ??= () => ({ matches: false, addEventListener() {} }); globalThis.document ??= { documentElement: { classList: { toggle() {} } } };
const root = new URL('../', import.meta.url), read = f => readFileSync(new URL(f, root), 'utf8'), html = read('index.html');
test('ทุกไฟล์ที่ index.html เรียกมีอยู่จริง', () => { for (const [, f] of html.matchAll(/(?:href|src)="((?:css|js|img|fonts|vendor)\/[^"?]+)/g)) assert.ok(existsSync(new URL(f, root)), f); });
test('import ในโมดูลมีไฟล์จริง และเลขรุ่นตรงกับที่ preload (ไม่ตรง = โหลดซ้ำสองรอบ/ได้ตัวแปรคนละชุด)', () => {
  const pre = new Map([...html.matchAll(/modulepreload" href="js\/([\w-]+\.js)(\?v=\w+)"/g)].map(m => [m[1], m[2]])), seen = new Map();
  for (const f of readdirSync(new URL('js/', root)).filter(x => x.endsWith('.js'))) for (const [, n, v] of read('js/' + f).matchAll(/(?:from |import\(?)'\.\/([\w-]+\.js)(\?v=\w+)?'/g)) {
    assert.ok(existsSync(new URL('js/' + n, root)), n); assert.ok(v, `${f} → ${n} ไม่มี ?v=`);
    if (seen.has(n)) assert.equal(v, seen.get(n), n); seen.set(n, v); if (pre.has(n)) assert.equal(v, pre.get(n), `preload ${n}`);
  }
});
test('ลดคุณภาพแสงเฉพาะเมื่อช้าจริง', async () => { const { tooSlow } = await import('../js/perf.js'); assert.equal(tooSlow(Array(60).fill(16.7)), false); assert.equal(tooSlow([...Array(50).fill(17), ...Array(10).fill(200)]), false); assert.equal(tooSlow(Array(60).fill(45)), true); });
