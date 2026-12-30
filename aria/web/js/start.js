// start.js — ปุ่ม "เริ่มการทำงาน": เล่นทรานซิชันบนเว็บ แล้วไปหน้าขับที่อยู่บน Pi (25 ธ.ค. 2026)
// เว็บ (https) กับหน้าขับ (http บน Pi) คนละโดเมน จึงเล่นฉากเดียวกันคนละครึ่ง: โลโก้ ARIA ค่อยๆ เต็มตามขั้นที่ผ่านจริง สีบอกสถานะ (aria-loader.js)
// ที่นี่: ถามคลาวด์ว่าหุ่นเปิดอยู่ไหม แล้วไปหน้าขับ · หน้าขับ (#start, drive-intro.js): รอ Pi กับ ESP32 ตอบจริงแล้วพุ่งทะลุโลโก้เข้าไป
import './aria-loader.js?v=2';
const DEFAULT = 'http://uchida-pi5.local:8000';
const KEY = 'aria.driveBase', WAIT_MS = 7000, CHECK_MS = 2500, FULL = 0.8;   // FULL = ระดับที่หน้าขับรับช่วงต่อ

export function driveBase() { try { return localStorage.getItem(KEY) || DEFAULT; } catch { return DEFAULT; } }
// รับ "192.168.1.20" / "192.168.1.20:8000" / "http://…" · ว่าง = กลับเป็นค่าเริ่มต้น · คืน null = ใช้ไม่ได้
export function parseBase(text) {
  const s = String(text ?? '').trim(); if (!s) return DEFAULT;
  try {
    const u = new URL(/^https?:\/\//i.test(s) ? s : `http://${s}`);
    if (!/^https?:$/.test(u.protocol) || u.username || !/^[a-z0-9.-]+$/i.test(u.hostname)) return null;
    return `${u.protocol}//${u.hostname}:${u.port || (u.protocol === 'https:' ? 443 : 8000)}`;
  } catch { return null; }
}
export function saveBase(text) { const b = parseBase(text); if (b) { try { localStorage.setItem(KEY, b); } catch { /* จำไม่ได้ก็ใช้ครั้งนี้ */ } } return b; }

let layer = null, mark = null, found = 'off', timers = [], onReset = null;
const later = (fn, ms) => timers.push(setTimeout(fn, ms));
function reset() {
  timers.forEach(clearTimeout); timers = [];
  mark?.stop(); mark = null; layer?.remove(); layer = null; onReset?.(); onReset = null;
  document.documentElement.classList.remove('igniting');
  const app = document.getElementById('app'); if (app) app.inert = false;
}
// กลับมาด้วยปุ่ม Back: เบราว์เซอร์อาจคืนหน้าที่ยังเป็นจอดำอยู่ → เก็บฉากออก
window.addEventListener('pageshow', e => { if (e.persisted) reset(); });

// s = สีที่หน้าขับต้องเปิดมาต่อ (ready/warn/off) · l = แสงที่เว็บใช้อยู่ (day/night)
function leave() { if (!layer) return; mark.level(FULL, 0.7); (window.ARIA_OPEN_DRIVE || (u => location.assign(u)))(`${driveBase()}/drive?s=${found}&l=${layer.classList.contains('day') ? 'day' : 'night'}#start`); later(failed, WAIT_MS); }
function failed() {
  if (!layer) return;
  mark.tone('bad'); mark.level(0.32, 2.2); mark.say('');
  layer.classList.add('failed');
  layer.querySelector('.ig-host').value = driveBase().replace(/^http:\/\//, '');
  layer.querySelector('.ig-host').focus();
}
// ถามคลาวด์ครั้งเดียวก่อนไป · คลาวด์ไม่เห็นหุ่นก็ยังลองต่อ เพราะหุ่นอาจอยู่ Wi‑Fi เดียวกันแต่ไม่มีเน็ต
async function checkThenGo(check) {
  const mine = layer; mark.tone('idle'); mark.level(0.3); mark.say('กำลังเช็คหุ่น');
  const least = new Promise(r => later(r, 1150)), s = await Promise.race([Promise.resolve().then(check).catch(() => null), new Promise(r => later(() => r(null), CHECK_MS))]);
  await least; if (layer !== mine || !layer) return;
  found = s?.key === 'ready' || s?.key === 'warn' ? s.key : 'off';
  mark.tone({ ready: 'link', warn: 'warn', off: 'idle' }[found]); mark.level(found === 'off' ? 0.45 : 0.62);
  mark.say(found === 'ready' ? 'หุ่นเปิดอยู่ กำลังต่อเข้าหน้าขับ' : found === 'warn' ? s.hint : 'คลาวด์ยังไม่เห็นหุ่น ลองต่อผ่าน Wi‑Fi');
  later(leave, found === 'ready' ? 650 : 1100);
}

export function startDrive(btn, done, check = () => null) {
  if (layer) return;
  onReset = done;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const r = btn.getBoundingClientRect(), W = innerWidth, H = innerHeight;
  layer = document.createElement('div');
  layer.className = document.body.classList.contains('night') ? 'ignite' : 'ignite day'; layer.setAttribute('role', 'dialog'); layer.setAttribute('aria-modal', 'true'); layer.setAttribute('aria-label', 'กำลังเปิดหน้าขับ');
  layer.innerHTML = `<form class="ig-fail"><h2>ยังต่อหุ่นไม่ได้</h2><p>เปิดหุ่นแล้วรอสักครู่ และให้เครื่องนี้อยู่ Wi‑Fi เดียวกับหุ่น ถ้าชื่อหุ่นใช้ไม่ได้ ให้ใส่ IP ที่จอหน้าหุ่น</p>
      <label>ที่อยู่หุ่น<input class="ig-host" autocomplete="off" autocapitalize="off" spellcheck="false"></label><p class="ig-err" role="alert"></p>
      <div><button type="button" class="ig-back">กลับเว็บ</button><button type="submit" class="ig-retry">ลองอีกครั้ง</button></div></form>`;
  const from = `inset(${r.top}px ${W - r.right}px ${H - r.bottom}px ${r.left}px round ${r.height / 2}px)`;
  document.body.appendChild(layer); mark = window.AriaLoader(layer); layer.prepend(mark.el); mark.draw();
  document.getElementById('app').inert = true;
  layer.querySelector('.ig-back').onclick = () => { window.stop(); reset(); btn.isConnected && btn.focus(); };
  layer.querySelector('form').onsubmit = e => {
    e.preventDefault();
    if (!saveBase(layer.querySelector('.ig-host').value)) { layer.querySelector('.ig-err').textContent = 'ที่อยู่ไม่ถูกต้อง ใส่ IP เช่น 192.168.1.20'; return; }
    layer.querySelector('.ig-err').textContent = ''; layer.classList.remove('failed'); checkThenGo(check);
  };
  checkThenGo(check);
  if (calm) return;
  document.documentElement.classList.add('igniting');                              // เว็บถอยลงไปข้างหลัง
  layer.animate([{ clipPath: from }, { clipPath: 'inset(0px 0px 0px 0px round 0px)' }], { duration: 720, easing: 'cubic-bezier(.7, 0, .15, 1)' });   // ปุ่มขยายเป็นทั้งจอ
}
