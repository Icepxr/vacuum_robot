// drive-state.js — หุ่นพร้อมขับไหม ดูจาก heartbeat ที่ Pi ส่งขึ้นคลาวด์ (25 ธ.ค. 2026)
// ออฟไลน์ก็ยังลองขับได้: คลาวด์รู้แค่ว่า Pi ต่อเน็ตอยู่ไหม หุ่นที่อยู่วงแลนเดียวกันแต่ไม่มีเน็ตจะขึ้นออฟไลน์ทั้งที่ขับได้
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
