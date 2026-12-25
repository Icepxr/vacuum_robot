// start-orb.js — ปุ่ม "เริ่มการทำงาน" แบบวงคลื่น บอกสถานะหุ่นจาก heartbeat ที่ Pi ส่งขึ้นคลาวด์ (25 ธ.ค. 2026)
// พร้อมขับ = คลื่นม่วงแผ่ออกต่อเนื่อง · เปิดอยู่แต่ขับไม่ได้ = คลื่นเหลืองช้า · ออฟไลน์ = วงนิ่ง · ตัวหนังสือบอกสถานะเสมอ ไม่พึ่งสีอย่างเดียว
// กดได้ทุกสถานะ: คลาวด์รู้แค่ว่า Pi ต่อเน็ตอยู่ไหม — หุ่นที่อยู่วงแลนเดียวกันแต่ไม่มีเน็ตจะขึ้นออฟไลน์ทั้งที่ขับได้
export const FRESH_MS = 70_000;   // Pi ส่งทุก 20 วิ (mrc-beat) → หายเกิน 3 ครั้ง + เผื่อเน็ตช้า 10 วิ = ถือว่าออฟไลน์

// ตรรกะล้วน · dev = แถวใน devices · seenAt = เวลาในเครื่องนี้ที่เห็น last_seen_at ขยับล่าสุด (กันนาฬิกาเครื่องเพี้ยน)
export function driveState(dev, now = Date.now(), seenAt = 0, failed = false) {
  if (failed) return { key: 'unknown', title: 'เช็คสถานะไม่ได้', hint: 'เว็บต่อเน็ตไม่ได้' };
  if (!dev) return { key: 'off', title: 'ยังไม่มีหุ่น', hint: 'ยังไม่ได้ลงทะเบียน' };
  const age = dev.last_seen_at ? now - Date.parse(dev.last_seen_at) : Infinity;
  if (!(Math.abs(age) < FRESH_MS || (seenAt && now - seenAt < FRESH_MS))) return { key: 'off', title: 'หุ่นออฟไลน์', hint: ago(age) };
  if (dev.cam_ok == null) return { key: 'warn', title: 'ยังขับไม่ได้', hint: 'Pi เปิดแล้ว โปรแกรมขับยังไม่ขึ้น' };
  if (dev.warn === 'NOESP') return { key: 'warn', title: 'ยังขับไม่ได้', hint: 'บอร์ด ESP32 ไม่ตอบ' };
  if (dev.warn === 'HOT') return { key: 'warn', title: 'Pi ร้อนเกิน', hint: 'พักเครื่องก่อนขับ' };
  if (!dev.cam_ok) return { key: 'warn', title: 'ไม่มีภาพ', hint: 'กล้องไม่ตอบ ขับได้เฉพาะตอนเห็นตัวหุ่น' };
  return { key: 'ready', title: 'พร้อมขับ', hint: 'หุ่นเปิดอยู่' };
}
function ago(ms) {
  if (!Number.isFinite(ms)) return 'ยังไม่เคยเห็น';
  const m = Math.max(1, Math.round(ms / 60000));
  return 'เห็นล่าสุด ' + (m < 60 ? `${m} นาทีก่อน` : m < 1440 ? `${Math.round(m / 60)} ชม. ก่อน` : `${Math.round(m / 1440)} วันก่อน`);
}

// amp = ความพลิ้วของวง (px) · speed = วงต่อวินาที · on = ความเข้ม
const LOOK = {
  ready: { rgb: null, amp: 4.2, speed: 0.42, on: 1 }, warn: { rgb: [255, 178, 60], amp: 2.4, speed: 0.17, on: 0.8 },
  off: { rgb: [150, 138, 190], amp: 0, speed: 0, on: 0.34 }, unknown: { rgb: [150, 138, 190], amp: 1.2, speed: 0.1, on: 0.34 },
};
const calm = matchMedia('(prefers-reduced-motion: reduce)');
// พร้อมขับ = สีของธีมที่เลือก (--acc)
const accentRgb = () => { const h = getComputedStyle(document.documentElement).getPropertyValue('--acc').trim(); return /^#[0-9a-f]{6}$/i.test(h) ? [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)) : [166, 107, 255]; };
let root = null, cv, cur = null, want = LOOK.unknown, raf = 0, last = 0, phase = 0, wob = 0;

function build() {
  root = document.createElement('div'); root.className = 'orb-core';
  root.innerHTML = `<canvas aria-hidden="true"></canvas>
    <button type="button" class="start-btn" data-action="start-drive"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.4"/><path d="M3.4 10.2 9.7 11.4M20.6 10.2l-6.3 1.2M12 14.4V21"/></svg><span>เริ่ม<br>การทำงาน</span></button>`;
  cv = root.querySelector('canvas'); cur = { ...LOOK.unknown, rgb: [...LOOK.unknown.rgb] };
  document.addEventListener('visibilitychange', kick); calm.addEventListener('change', kick);
}
export function mountOrb(slot, state, guest) {
  if (!slot) return;
  if (!root) build();
  slot.appendChild(root); setOrb(state, guest); kick();
}
export function setOrb(s, guest) {
  if (!root) return;
  const b = root.querySelector('button'); b.disabled = !!guest; b.title = guest ? 'ผู้ชมขับหุ่นไม่ได้' : `${s.title} ${s.hint}`; b.setAttribute('aria-label', `เริ่มการทำงาน เปิดหน้าขับ สถานะ ${s.title}`);
  root.dataset.state = s.key; want = LOOK[s.key]; kick();
}
function kick() { if (!raf && root?.isConnected && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } }
function frame(t) {
  raf = 0; if (!root.isConnected) return;
  const dt = Math.min(0.05, last ? (t - last) / 1000 : 0.016); last = t; const k = calm.matches ? 1 : 1 - Math.exp(-dt * 2.6);
  for (const n of ['amp', 'speed', 'on']) cur[n] += (want[n] - cur[n]) * k; const rgb = want.rgb || accentRgb(); cur.rgb = cur.rgb.map((v, i) => v + (rgb[i] - v) * k);
  if (!calm.matches) { phase = (phase + dt * cur.speed) % 1; wob += dt * (0.4 + cur.speed * 2.2); }
  paint();
  const settled = Math.abs(want.on - cur.on) < 0.004 && cur.speed < 0.004 && want.speed === 0;   // ออฟไลน์ = วงนิ่ง หยุดวาด ไม่กินแบต
  if (!settled && !calm.matches) raf = requestAnimationFrame(frame);
}
function paint() {
  const S = cv.clientWidth, d = Math.min(2, devicePixelRatio || 1), W = Math.round(S * d); if (!S) return; if (cv.width !== W) cv.width = cv.height = W;
  const c = cv.getContext('2d'), m = S / 2, r0 = m * 0.57, span = m * 0.4, [r, g, b] = cur.rgb.map(Math.round), N = 5;
  c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, S, S); 
  const halo = c.createRadialGradient(m, m, r0 * 0.9, m, m, m); halo.addColorStop(0, `rgba(${r},${g},${b},${0.2 * cur.on})`); halo.addColorStop(1, `rgba(${r},${g},${b},0)`); c.fillStyle = halo; c.fillRect(0, 0, S, S);
  for (let i = 0; i < N; i++) {
    const p = (i + phase) / N, rad = r0 + span * p, a = Math.min(1, p * 5) * (1 - p) ** 1.25 * cur.on, amp = cur.amp * (0.35 + p);
    c.beginPath();
    for (let j = 0; j <= 90; j++) { const th = j / 90 * Math.PI * 2, q = rad + amp * (Math.sin(th * 3 + wob * 1.3 + i * 1.1) * 0.6 + Math.sin(th * 5 - wob * 0.9 + i * 2) * 0.4); c[j ? 'lineTo' : 'moveTo'](m + Math.cos(th) * q, m + Math.sin(th) * q); }
    c.closePath(); c.lineWidth = 1 + 1.6 * (1 - p); c.strokeStyle = `rgba(${r},${g},${b},${a})`; c.stroke(); c.fillStyle = `rgba(${r},${g},${b},${a * 0.07})`; c.fill();
  }
}
