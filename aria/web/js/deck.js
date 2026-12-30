// deck.js — หน้าหลักแบบห้องคนขับ: ซุ้มแสง แถบเลื่อนเข้าเกียร์ D และแผ่นรายละเอียด (26 ธ.ค. 2026) · ย้ายมาจาก design/aria-drive-prototype (pages.js, slide.js)
// ไม่คุยกับหุ่นเอง: เลื่อนสุดหรือยืนยันในแผ่น = เรียก drive() ที่ app.js ส่งมา
const $ = s => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion: reduce)');

// ซุ้มแสงหลังหุ่น: หน้าปัดครึ่งวงตั้งบนเส้นขอบฟ้า ขีดสว่างหันตามหุ่น (--turn จาก robot.js)
export function archway() {
  const ticks = '<circle r="409" pathLength="360" stroke-width="13" stroke-dasharray=".42 2.58" stroke-dashoffset=".21"/><circle r="402" pathLength="360" stroke-width="25" stroke-dasharray=".7 29.3" stroke-dashoffset=".35"/>', svg = (c, x) => `<svg class="${c}" viewBox="-500 -500 1000 1000">${x}</svg>`;
  return `<div class="model" aria-hidden="true"><div class="arch"><i></i>${svg('band', '<circle r="457" stroke-width="42" opacity=".2"/><circle r="478" stroke-width="2.6"/><circle r="436" stroke-width="1.2" opacity=".6"/><circle r="330" stroke-width="1" opacity=".4"/>')}${svg('marks', ticks)}${svg('marks lit', ticks)}</div></div>`;
}

// เกียร์ D = ไฟหน้าหุ่นติด ทางวิ่งขึ้น · กลับ P = ปุ่มไหลกลับเอง (transition ใน home.css)
export const inDrive = () => !!$('.deck.driving');
export function gear(on) {
  const deck = $('.deck'), btn = $('.shifter'); if (!deck || !btn) return;
  deck.classList.toggle('driving', on); btn.querySelector('.slideword').textContent = on ? 'กำลังเปิดหน้าขับ' : 'เลื่อนเพื่อเริ่มขับ';
}

let slide = null, quiet = 0;                                               // quiet = เวลาที่ click หลังลากต้องเงียบ
const g = { x: 0, v: 0, goal: 0, w: 13, go: false, raf: 0, last: 0 };
const soft = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
function paint(btn, dist) {
  const r = g.x / dist, s = btn.style;
  s.setProperty('--travel', g.x.toFixed(2) + 'px'); s.setProperty('--angle', (r * 360).toFixed(1) + 'deg');
  s.setProperty('--remain', (1 - soft(0.04, 0.4, r)).toFixed(3)); s.setProperty('--target', (1 - soft(0.62, 0.86, r)).toFixed(3));
}
// ลาก: ปุ่มตามนิ้วแบบหน่วงนิด · ปล่อย: สปริงหน่วงวิกฤตจากความเร็วนิ้ว ไม่เด้งเลยปลาย
function run(btn, dist, drive) {
  cancelAnimationFrame(g.raf); g.last = performance.now();
  const step = t => {
    const dt = Math.min(0.034, Math.max(0.001, (t - g.last) / 1000)); g.last = t;
    if (!btn.isConnected) { g.x = g.v = 0; g.go = false; slide = null; return; }   // หน้าถูกวาดใหม่ระหว่างลาก
    if (slide) { const n = g.x + (g.goal - g.x) * (1 - Math.exp(-dt / 0.032)); g.v += ((n - g.x) / dt - g.v) * 0.35; g.x = n; }
    else {
      const d = g.x - g.goal, k = g.v + g.w * d, e = Math.exp(-g.w * dt);
      g.x = g.goal + (d + k * dt) * e; g.v = (g.v - g.w * k * dt) * e;
      if (g.x < 0 || g.x > dist) { g.x = Math.min(dist, Math.max(0, g.x)); g.v = 0; }
      if (Math.abs(g.x - g.goal) < 0.4 && Math.abs(g.v) < 12) {
        g.x = g.goal; g.v = 0; paint(btn, dist);
        if (g.go) { g.go = false; drive(); }
        btn.removeAttribute('style'); void btn.offsetWidth; btn.classList.remove('pressed'); return;
      }
    }
    paint(btn, dist); g.raf = requestAnimationFrame(step);
  };
  g.raf = requestAnimationFrame(step);
}

export function mountDeck(drive) {
  document.addEventListener('pointerdown', e => {
    const btn = e.target.closest('.shifter:enabled'); if (!btn || e.button !== 0 || slide || g.go || inDrive()) return;
    btn.setPointerCapture(e.pointerId);
    const dist = btn.clientWidth - btn.querySelector('.knob').offsetWidth - 12; if (!btn.classList.contains('pressed')) g.x = g.v = 0;
    slide = { btn, dist, id: e.pointerId, x: e.clientX - g.x, from: e.clientX, moved: false };
    g.goal = g.x; btn.classList.add('pressed', 'held'); run(btn, dist, drive);
  });
  document.addEventListener('pointermove', e => {
    if (!slide || e.pointerId !== slide.id) return;
    g.goal = Math.min(slide.dist, Math.max(0, e.clientX - slide.x)); if (Math.abs(e.clientX - slide.from) > 5) slide.moved = true;
  });
  for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) document.addEventListener(ev, e => {
    if (!slide || slide.id !== e.pointerId) return;
    const { btn, dist, moved } = slide, at = g.goal / dist; slide = null; btn.classList.remove('held'); if (moved) quiet = performance.now() + 350;
    g.go = ev === 'pointerup' && (at >= 0.79 || (at > 0.5 && at + g.v / dist * 0.12 >= 0.9));
    g.goal = g.go ? dist : 0; g.w = g.go ? 20 : 13; if (calm.matches) { g.x = g.goal; g.v = 0; }
  });
  // แตะเฉยๆ หรือใช้คีย์บอร์ด = ถามยืนยันก่อน กันกดพลาด · แผ่นรายละเอียดเปิดจาก data-sheet
  document.addEventListener('click', e => {
    if (e.target.matches('.deck dialog')) { const r = e.target.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) e.target.close(); return; }
    const b = e.target.closest('.deck [data-sheet], .deck [data-shut]'); if (!b) return;
    if (b.matches('[data-shut]')) return b.closest('dialog').close();
    if (b.matches('.shifter') && ((e.detail && performance.now() < quiet) || inDrive())) return;
    document.getElementById(b.dataset.sheet)?.showModal();
  });
}
