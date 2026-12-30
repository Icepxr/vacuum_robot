import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, existsSync } from 'node:fs';
const root = new URL('../', import.meta.url), css = ['pages', 'home'].map(f => readFileSync(new URL(`css/${f}.css`, root), 'utf8')).join('\n').replace(/\/\*[^]*?\*\//g, '');
// แยกที่จุลภาคนอกวงเล็บ (:is(…) ซ้อนกันได้)
const tops = h => { let d = 0, o = ['']; for (const c of h) { if (c === '(') d++; if (c === ')') d--; if (c === ',' && !d) o.push(''); else o[o.length - 1] += c; } return o; };
test('ทุกกฎของ pages.css/home.css อยู่ใต้ body.pg และไม่แตะหน้าเข้าสู่ระบบ', () => {
  const open = new Set(['.scene,.notch,.lamp', '.mobile-logo button']), flat = css.replace(/@keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}/g, '').replace(/@media[^{]*\{/g, '').replace(/@(property|font-face)[^{]*\{[^}]*\}/g, '');
  for (const [, head] of flat.matchAll(/([^{}]+)\{[^{}]*\}/g)) { const h = head.trim(); if (!open.has(h)) for (const s of tops(h)) { assert.match(s.trim(), /^body\.pg/, h); assert.doesNotMatch(s, /\.gt\b|#gate/, h); } }
});
test('ฟอนต์ที่ pages.css เรียกมีไฟล์จริง', () => { for (const [, f] of css.matchAll(/url\(\.\.\/([^?)]+)/g)) assert.ok(existsSync(new URL(f, root)), f); });
test('แถบเลื่อนกับแผ่นยืนยันบนหน้าหลักต่อกับการเปิดหน้าขับตัวเดียวกัน', () => {
  const app = readFileSync(new URL('js/app.js', root), 'utf8');
  assert.match(app, /mountDeck\(goDrive\)/); assert.match(app, /act === 'start-drive'\) \{[^}]*goDrive\(\)/); assert.match(app, /function goDrive\(\) \{\s*if \(state\.guest/);
  for (const [, id] of app.matchAll(/data-sheet="([\w-]+)"/g)) assert.ok(app.includes(`sheet('${id}'`), id);
  for (let i = 0; i < 360; i += 10) assert.ok(existsSync(new URL(`img/r5/day-${String(i).padStart(3, '0')}.webp`, root)), `day ${i}`);
});
