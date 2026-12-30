import test from 'node:test'; import assert from 'node:assert'; import { readFileSync, existsSync } from 'node:fs';
const web = new URL('../', import.meta.url), pi = new URL('../../../11_pi5_vision/src/static/', import.meta.url);
test('ตัวโหลดโลโก้ฝั่งเว็บกับฝั่ง Pi ต้องเป็นไฟล์เดียวกัน', { skip: !existsSync(pi) }, () => {
  for (const [a, b] of [['js/aria-loader.js', 'aria-loader.js'], ['css/aria-loader.css', 'aria-loader.css']]) assert.equal(readFileSync(new URL(a, web), 'utf8'), readFileSync(new URL(b, pi), 'utf8'));
});
