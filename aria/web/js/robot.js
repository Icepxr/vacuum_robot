// robot.js — หุ่น R5 กลางหน้าหลัก (25 ธ.ค. 2026 · รอบ 3 26 ธ.ค.: ตัดฉากหลังออก ยืนในห้องเดียวกับทุกหน้า)
// 36 มุม ทุก 10° เรนเดอร์จาก 05_CAD/ARIA_Visor_R5/cad/01_R5_Visor.step ด้วย Blender Cycles (design/r5-turntable/) · ลากเพื่อหมุน
// กลางคืน 3 ชุดตามสถานะจริง: on ม่วง · warn เหลือง · off ดับ · กลางวันชุดเดียว (day) สถานะอยู่ที่วงแสงใต้หุ่นกับข้อความ
// เปิดหน้ามาโหลดแค่ภาพหุ่นกับเงา มุมที่เหลือโหลดตอนเครื่องว่าง · .view มีตัวเดียวตลอดอายุหน้า render() ของ app.js เขียน innerHTML ใหม่ก็ย้ายกลับเข้าช่องเดิม
import { createRing } from './ring.js?v=1';
const N = 36, DEG = 360 / N, V = 'v=2', DIR = 'img/r5/';
const CROP = { x: 0.25, y: 0.17, w: 0.5, h: 0.83 };                       // ส่วนของกรอบที่ภาพหุ่นครอบ (ตรงกับ crop ใน scene.py)
const CAM = { yaw: 28, d: 1240, z: 330, ty: 118, k: 44 / 36 };            // กล้องตัวเดียวกับที่เรนเดอร์ ใช้วางวงแสง
const HOME = 30;                                                          // ท่าพัก: หันหน้าเข้ากล้อง
const SETS = { ready: 'on', warn: 'warn', off: 'off', unknown: 'off' };
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let view = null, ring = null, cv, ctx, low, lowCtx, set = null, prev = null, fade = 1, raf = 0, last = 0, turn = HOME, to = HOME, vel = 0, drag = null, small = false, warmed = {};
const frames = {};                                                        // 'on:12' → รูปที่โหลดเสร็จแล้ว (เบราว์เซอร์ถอดรหัสตอนวาด ไม่กองในแรม)

const src = (s, i) => `${DIR}${s === 'm' || s === 'day' ? '' : small || s === 'warn' ? 's-' : 'l-'}${s}-${String(i * DEG).padStart(3, '0')}.webp?${V}`;
function want(s, i) {
  const k = `${s}:${i}`; if (frames[k]) return frames[k];
  const im = new Image(); im.decoding = 'async';
  return frames[k] = { im, ok: false, done: new Promise(res => {
    im.onload = () => { frames[k].ok = true; kick(); res(); };
    im.onerror = () => { setTimeout(() => { delete frames[k]; }, 4000); res(); };      // เน็ตหลุด: ลองใหม่ได้อีกหลัง 4 วิ ไม่ยิงรัว
    im.src = src(s, i);
  }) };
}
const idx = t => ((Math.round(t / DEG) % N) + N) % N;
// มุมที่ยังโหลดไม่เสร็จ ใช้มุมใกล้สุดที่มีแล้ว ไม่ให้หุ่นหายระหว่างลาก
function pick(s, i) { for (let d = 0; d <= N / 2; d++) for (const j of [i + d, i - d]) { const n = (j + N) % N, f = frames[`${s}:${n}`]; if (f?.ok) return { im: f.im, n }; } return null; }
async function warm(s) {                                                  // โหลดมุมที่เหลือ ใกล้มุมที่ดูอยู่ก่อน ทีละ 4
  if (warmed[s]) return; warmed[s] = true; const c = idx(turn), q = Array.from({ length: N }, (_, n) => (c + (n % 2 ? -(n + 1) / 2 : n / 2) + N) % N);
  await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) { const i = q.shift(); await Promise.all([want(s, i).done, want('m', i).done]); } }));
}
const whenIdle = f => window.requestIdleCallback ? requestIdleCallback(f, { timeout: 2500 }) : setTimeout(f, 600);

function kick() { if (!raf && view?.isConnected) raf = requestAnimationFrame(tick); }
function tick(t) {
  raf = 0; const dt = Math.min(50, t - last || 16); last = t; let move = false;
  if (!drag && Math.abs(vel) > 0.004) { to += vel * dt; vel *= Math.exp(-dt / 260); move = true; }
  const d = to - turn; if (Math.abs(d) > 0.2) { turn += d * (calm.matches ? 1 : 1 - Math.exp(-dt / 110)); move = true; } else turn = to;
  if (fade < 1) { fade = calm.matches ? 1 : Math.min(1, fade + dt / 700); move = true; }
  paint(); if (move) kick();
}
function paint() {
  const i = idx(turn), hit = pick(set, i), a = hit?.im; want(set, i); want('m', i); if (!a) return;
  const sil = frames[`m:${hit.n}`]; if (!sil?.ok) { want('m', hit.n); return; }   // เงาต้องมุมเดียวกับภาพ ยังไม่มาก็ค้างภาพเดิมไว้
  const old = fade < 1 && prev && frames[`${prev}:${hit.n}`]; ring.mask(sil.im);
  if (cv.width !== a.naturalWidth) { cv.width = a.naturalWidth; cv.height = a.naturalHeight; }
  const all = (c, im) => c.drawImage(im, 0, 0, c.canvas.width, c.canvas.height);
  ctx.globalAlpha = 1; all(ctx, old?.ok ? old.im : a);
  if (old?.ok) { ctx.globalAlpha = fade * fade * (3 - 2 * fade); all(ctx, a); ctx.globalAlpha = 1; }
  ctx.globalCompositeOperation = 'destination-in'; all(ctx, sil.im); ctx.globalCompositeOperation = 'source-over';
  lowCtx.clearRect(0, 0, low.width, low.height); all(lowCtx, cv);                 // เงาสะท้อนบนพื้น ภาพเล็กพอเพราะเบลออยู่แล้ว
  view.closest('.deck')?.style.setProperty('--turn', turn.toFixed(1) + 'deg'); view.classList.add('live');
}

function build() {
  small = Math.min(innerWidth, screen.width || innerWidth) < 760;
  view = document.createElement('div'); view.className = 'view';
  cv = document.createElement('canvas'); cv.className = 'robot-cv'; cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', 'หุ่น ARIA ลากหรือกดลูกศรซ้ายขวาเพื่อหมุนดูรอบตัว');
  low = document.createElement('canvas'); low.className = 'mirror'; low.width = 240; low.height = 224; low.setAttribute('aria-hidden', 'true'); lowCtx = low.getContext('2d');
  for (const c of [cv, low]) Object.assign(c.style, { left: `${CROP.x * 100}%`, top: `${CROP.y * 100}%`, width: `${CROP.w * 100}%`, height: `${CROP.h * 100}%` });
  ctx = cv.getContext('2d'); ring = createRing(CAM, CROP); view.append(low, cv, ring.el);
  const spin = () => warm(set);
  cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, t: e.timeStamp }; vel = 0; cv.setPointerCapture(e.pointerId); spin(); });
  cv.addEventListener('pointermove', e => { if (!drag) return; const dx = (e.clientX - drag.x) * 360 / (cv.clientWidth * 1.15), dt = Math.max(4, e.timeStamp - drag.t); to += dx; vel = vel * 0.6 + dx / dt * 0.4; drag = { x: e.clientX, t: e.timeStamp }; kick(); });
  const end = e => { if (!drag) return; if (e.timeStamp - drag.t > 80 || calm.matches) vel = 0; vel = Math.max(-0.5, Math.min(0.5, vel)); drag = null; kick(); };
  for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, end);
  cv.addEventListener('dblclick', () => { vel = 0; robotPose(); });
  cv.addEventListener('keydown', e => { const d = { ArrowLeft: -20, ArrowRight: 20 }[e.key]; if (d) { e.preventDefault(); spin(); vel = 0; to = Math.round((to + d) / DEG) * DEG; kick(); } });
}
export function mountRobot(slot) {
  if (!slot) return;
  if (!view) build();
  if (view.parentElement !== slot) { if (view.isConnected && slot.isConnected && slot.moveBefore) slot.moveBefore(view, slot.firstChild); else slot.prepend(view); }   // moveBefore = ย้ายโดยภาพไม่กะพริบ
  kick(); ring.kick();
}
// แสงห้องอ่านจาก body.night ที่ pages.js ใส่ · เรียกซ้ำได้เมื่อสถานะหรือแสงเปลี่ยน
export function robotLight(key) {
  if (!view) build();
  const real = SETS[key] || 'off', s = document.body.classList.contains('night') ? real : 'day'; ring.look({ on: 'ready' }[real] || real); if (s === set) return;
  prev = set; set = s; fade = prev ? 0 : 1;
  want(s, idx(turn)).done.then(() => { if (set === s && prev) { fade = 0; kick(); } });
  const net = navigator.connection; if (!net?.saveData && !/2g|3g/.test(net?.effectiveType || '')) whenIdle(() => { if (set === s) warm(s); });
  kick();
}
// กลับท่าพัก (หันหน้าเข้ากล้อง) · ใช้ตอนเข้าเกียร์ D ให้ไฟหน้าตรงกับทางวิ่ง
export function robotPose() { vel = 0; to = Math.round((turn - HOME) / 360) * 360 + HOME; kick(); }
