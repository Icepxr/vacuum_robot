// perf.js — ปรับความละเอียดของแสงตามแรงเครื่อง (25 ธ.ค. 2026)
// วัดเวลาระหว่างเฟรมจริงขณะหน้าเปิดอยู่ · ช้าเกินติดกัน = ลดทีละขั้น: 0 เต็ม → 1 แสงละเอียดน้อยลง → 2 + เลิกเบลอหลังแผง → 3 แสงหยุดนิ่ง
// ลดอย่างเดียวไม่เพิ่มกลับ (กันสลับไปมา) · จำไว้ถึงปิดแท็บ
const KEY = 'aria.perf', subs = new Set();
let level = 0; try { level = Math.min(3, Number(sessionStorage.getItem(KEY)) || 0); } catch {}
export const perf = { get level() { return level; }, get scale() { return [1, 0.65, 0.5, 0.5][level]; }, get still() { return level >= 3; }, on(f) { subs.add(f); return () => subs.delete(f); } };
const apply = () => document.documentElement.classList.toggle('lite', level >= 2);
apply();
// ตรรกะล้วน: median ของช่วงเฟรม (ms) → ควรลดไหม · 34 ms = ต่ำกว่า ~30 เฟรม/วิ
export const tooSlow = gaps => { const s = [...gaps].sort((a, b) => a - b); return s.length >= 40 && s[s.length >> 1] > 34; };
export function watchFrames() {
  let last = 0, gaps = [], skip = 30;                                      // 30 เฟรมแรกหลังเปิด/กลับมาที่แท็บไม่นับ
  const tick = t => {
    if (document.hidden) { last = 0; gaps = []; skip = 30; return; }
    if (last && !skip) gaps.push(t - last); else if (skip) skip--;
    last = t;
    if (gaps.length >= 60) {
      if (tooSlow(gaps)) { level++; skip = 30; try { sessionStorage.setItem(KEY, level); } catch {} apply(); subs.forEach(f => f()); if (level >= 3) return; gaps = []; }
      else { gaps = []; last = 0; skip = 10; setTimeout(() => requestAnimationFrame(tick), 8000); return; }   // ผ่านแล้ว: เช็คซ้ำห่างๆ ไม่กินแรงเอง
    }
    requestAnimationFrame(tick);
  };
  document.addEventListener('visibilitychange', () => { if (!document.hidden && level < 3) requestAnimationFrame(tick); });
  requestAnimationFrame(tick);
}
