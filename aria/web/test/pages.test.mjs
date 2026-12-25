import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, existsSync } from 'node:fs';
const root = new URL('../', import.meta.url), css = readFileSync(new URL('css/pages.css', root), 'utf8').replace(/\/\*[^]*?\*\//g, '');
// แยกที่จุลภาคนอกวงเล็บ (:is(…) ซ้อนกันได้)
const tops = h => { let d = 0, o = ['']; for (const c of h) { if (c === '(') d++; if (c === ')') d--; if (c === ',' && !d) o.push(''); else o[o.length - 1] += c; } return o; };
test('สไตล์ของสี่หน้าไม่รั่วไปหน้าหลัก: ทุกกฎอยู่ใต้ body.pg', () => {
  const open = new Set(['.scene,.notch,.lamp', '.mobile-logo button']), flat = css.replace(/@media[^{]*\{/g, '').replace(/@(property|font-face|keyframes)[^{]*\{[^}]*\}/g, '');
  for (const [, head] of flat.matchAll(/([^{}]+)\{[^{}]*\}/g)) { const h = head.trim(); if (!open.has(h)) for (const s of tops(h)) assert.match(s.trim(), /^body\.pg/, h); }
});
test('ฟอนต์ที่ pages.css เรียกมีไฟล์จริง', () => { for (const [, f] of css.matchAll(/url\(\.\.\/([^?)]+)/g)) assert.ok(existsSync(new URL(f, root)), f); });
