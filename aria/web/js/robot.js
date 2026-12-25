// robot.js — หุ่น R5 กลางห้องโชว์ (25 ธ.ค. 2026 · รอบ 2: ภาพเรนเดอร์จริงจาก CAD แทน WebGL)
// 36 มุม ทุก 10° เรนเดอร์จาก 05_CAD/ARIA_Visor_R5/cad/01_R5_Visor.step ด้วย Blender Cycles (design/r5-turntable/) · ลากเพื่อหมุน
// ฉากหลังกับตัวหุ่นแยกชั้น: ฉากนิ่งภาพเดียว ตัวหุ่นเปลี่ยนตามมุม · ไฟหุ่น 3 แบบตามสถานะจริง: on ม่วง · warn เหลือง · off ดับ
// เปิดหน้ามาโหลดแค่ 2 ภาพ (~150 KB) มุมที่เหลือโหลดตอนเครื่องว่าง · .view มีตัวเดียวตลอดอายุหน้า render() ของ app.js เขียน innerHTML ใหม่ก็ย้ายกลับเข้าช่องเดิม
import { createRing } from './ring.js?v=1';
const N = 36, DEG = 360 / N, V = 'v=2', DIR = 'img/r5/';
const CROP = { x: 0.25, y: 0.17, w: 0.5, h: 0.83 };                       // ส่วนของฉากที่ภาพหุ่นครอบ (ตรงกับ crop ใน scene.py)
const CAM = { yaw: 28, d: 1240, z: 330, ty: 118, k: 44 / 36 };            // กล้องตัวเดียวกับที่เรนเดอร์ ใช้วางจุดบนตัวหุ่น
const SETS = { ready: 'on', warn: 'warn', off: 'off', unknown: 'off' };
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let view = null, ring = null, cv, ctx, plates = {}, set = null, prev = null, fade = 1, raf = 0, last = 0, turn = 0, to = 0, vel = 0, drag = null, small = false, warmed = {};
const frames = {};                                                        // 'on:12' → รูปที่โหลดเสร็จแล้ว (เบราว์เซอร์ถอดรหัสตอนวาด ไม่กองในแรม)

const src = (s, i) => `${DIR}${s === 'm' ? '' : small || s === 'warn' ? 's-' : 'l-'}${s}-${String(i * DEG).padStart(3, '0')}.webp?${V}`;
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
  const old = fade < 1 && prev && pick(prev, i)?.im, sil = frames[`m:${hit.n}`]; if (sil?.ok) ring.mask(sil.im);   // เงาหุ่นต้องมุมเดียวกับภาพที่วาด
  if (cv.width !== a.naturalWidth) { cv.width = a.naturalWidth; cv.height = a.naturalHeight; }
  ctx.globalAlpha = 1; ctx.drawImage(old || a, 0, 0, cv.width, cv.height);
  if (old) { ctx.globalAlpha = fade * fade * (3 - 2 * fade); ctx.drawImage(a, 0, 0, cv.width, cv.height); }
  view.classList.add('live'); view.parentElement?.classList.add('live'); spots();
}
// จุดบนตัวหุ่น (.spot data-p="x,y,z" มม. · data-n = มุมที่ผิวนั้นหันไป) ฉายด้วยกล้องตัวเดียวกับภาพ
function spots() {
  const slot = view.parentElement, W = view.clientWidth, H = view.clientHeight, ox = view.offsetLeft - W / 2, oy = view.offsetTop, r = Math.PI / 180, a = idx(turn) * DEG * r, ya = CAM.yaw * r;
  const cp = Math.hypot(CAM.d, CAM.z - CAM.ty), fw = [-Math.cos(ya) * CAM.d / cp, -Math.sin(ya) * CAM.d / cp, (CAM.ty - CAM.z) / cp], rt = [-Math.sin(ya), Math.cos(ya), 0], up = [fw[2] * Math.cos(ya), fw[2] * Math.sin(ya), CAM.d / cp];
  slot?.querySelectorAll('.spot').forEach(el => {
    const [x, y, z] = el.dataset.p.split(',').map(Number), dx = x - 172, dy = y - 130, X = dx * Math.cos(a) - dy * Math.sin(a), Y = dx * Math.sin(a) + dy * Math.cos(a);
    const p = [X - Math.cos(ya) * CAM.d, Y - Math.sin(ya) * CAM.d, z - CAM.z], dot = q => p[0] * q[0] + p[1] * q[1] + p[2] * q[2], Z = dot(fw);
    el.style.transform = `translate(${ox + W * (0.5 + CAM.k * dot(rt) / Z)}px, ${oy + H * 0.5 - W * CAM.k * dot(up) / Z}px)`;
    el.classList.toggle('back', el.dataset.n != null && Math.cos((Number(el.dataset.n) + idx(turn) * DEG - CAM.yaw) * r) < 0.12);
  });
}

function build() {
  small = Math.min(innerWidth, screen.width || innerWidth) < 760;
  view = document.createElement('div'); view.className = 'view';
  for (const s of ['off', 'on', 'warn']) { const im = plates[s] = new Image(); im.className = 'plate'; im.alt = ''; im.draggable = false; view.append(im); }
  cv = document.createElement('canvas'); cv.className = 'robot-cv'; cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', 'หุ่น ARIA R5 ลากหรือกดลูกศรซ้ายขวาเพื่อหมุนดูรอบตัว');
  Object.assign(cv.style, { left: `${CROP.x * 100}%`, top: `${CROP.y * 100}%`, width: `${CROP.w * 100}%`, height: `${CROP.h * 100}%` });
  ctx = cv.getContext('2d', { alpha: false }); ring = createRing(CAM, CROP); view.append(cv, ring.el);
  const spin = () => { warm(set); view.classList.add('turned'); };
  cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, t: e.timeStamp }; vel = 0; cv.setPointerCapture(e.pointerId); spin(); });
  cv.addEventListener('pointermove', e => { if (!drag) return; const dx = (e.clientX - drag.x) * 360 / (cv.clientWidth * 1.15), dt = Math.max(4, e.timeStamp - drag.t); to += dx; vel = vel * 0.6 + dx / dt * 0.4; drag = { x: e.clientX, t: e.timeStamp }; kick(); });
  const end = e => { if (!drag) return; if (e.timeStamp - drag.t > 80 || calm.matches) vel = 0; vel = Math.max(-0.5, Math.min(0.5, vel)); drag = null; kick(); };
  for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, end);
  cv.addEventListener('dblclick', () => { vel = 0; to = Math.round(turn / 360) * 360; kick(); });
  cv.addEventListener('keydown', e => { const d = { ArrowLeft: -20, ArrowRight: 20 }[e.key]; if (d) { e.preventDefault(); spin(); vel = 0; to = Math.round((to + d) / DEG) * DEG; kick(); } });
  new ResizeObserver(() => { if (view.isConnected && view.classList.contains('live')) spots(); }).observe(view);
}
export function mountRobot(slot) {
  if (!slot) return;
  if (!view) build();
  if (view.parentElement !== slot) { if (view.isConnected && slot.isConnected && slot.moveBefore) slot.moveBefore(view, slot.firstChild); else slot.prepend(view); }   // moveBefore = ย้ายโดยภาพไม่กะพริบ
  if (view.classList.contains('live')) { slot.classList.add('live'); spots(); }
  kick(); ring.kick();
}
export function robotLight(key) {
  if (!view) build();
  const s = SETS[key] || 'off'; if (s === set) return;
  prev = set; set = s; fade = prev ? 0 : 1; ring.look({ on: 'ready' }[s] || s);
  if (!plates[s].src) plates[s].src = `${DIR}plate-${s}${small ? '-s' : ''}.webp?${V}`;
  const show = () => { if (set === s) for (const k in plates) plates[k].classList.toggle('on', k === s); };
  plates[s].decode().then(show, show);
  want(s, idx(turn)).done.then(() => { if (set === s && prev) { fade = 0; kick(); } });
  const net = navigator.connection; if (!net?.saveData && !/2g|3g/.test(net?.effectiveType || '')) whenIdle(() => { if (set === s) warm(s); });
  kick();
}
// กดเริ่มการทำงาน = หุ่นหันออกไปทางที่จะวิ่ง · กลับมาหน้านี้ = กลับท่าเดิม
export function robotPose(away) { vel = 0; to = Math.round(turn / 360) * 360 + (away ? 150 : 0); kick(); }
