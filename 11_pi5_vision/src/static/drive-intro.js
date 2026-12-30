// drive-intro.js — ครึ่งหลังของทรานซิชันจากเว็บ ARIA (ครึ่งแรก: aria/web/js/start.js) · ไม่ส่งคำสั่งใดๆ ไปหุ่น
// ต้องโหลดก่อน drive.js: ตอนม่านยังปิด (ไม่เกิน ~4 วิ) กันคีย์บอร์ด/จอยเกมไม่ให้ขับหุ่นทั้งที่ยังไม่เห็นภาพ
// Space และปุ่ม B ของจอย = หยุดฉุกเฉิน ผ่านได้เสมอ
(() => {
  const root = document.documentElement;
  const q = new URLSearchParams(location.search), from = q.get("s"), web = location.hash === "#start", KEY = "aria.drive.theme";
  // แสงของหน้าขับ: มาจากเว็บ = ใช้แสงเดียวกับเว็บ · เปิดตรงๆ = ที่เลือกไว้ล่าสุด (ครั้งแรกกลางคืน) · ตั้งก่อนวาดหน้า กันจอกะพริบ
  let theme = web && /^(day|night)$/.test(q.get("l")) ? q.get("l") : null;
  try { if (theme) localStorage.setItem(KEY, theme); else theme = localStorage.getItem(KEY); } catch (_) {}
  root.dataset.theme = theme === "day" ? "day" : "night";
  if (!web) return;
  root.classList.add("from-web", "arriving");
  const box = document.getElementById("curtain"); box.classList.toggle("day", theme === "day");
  const mark = window.AriaLoader(box, { ready: "link", warn: "warn" }[from]), t0 = performance.now(); let shut = true;
  try { history.replaceState({ ariaWeb: true }, "", location.pathname); } catch (_) {}   // รีเฟรช = เข้าหน้าขับตรงๆ · ariaWeb = ปุ่ม P กลับเว็บได้
  mark.jump(from === "off" ? 0.6 : 0.72); mark.level(0.86, 0.6); mark.say("กำลังต่อหุ่น");   // รับช่วงจากเว็บ
  const guard = (e) => { if (shut && e.key !== " ") e.stopImmediatePropagation(); };
  window.addEventListener("keydown", guard, true);
  const pads = navigator.getGamepads ? navigator.getGamepads.bind(navigator) : null; let wait = true;   // สติ๊กที่ดันค้างมา ต้องปล่อยก่อนหนึ่งครั้ง
  if (pads) Object.defineProperty(navigator, "getGamepads", { configurable: true, value: () => {
    const all = pads() || [], gp = all[0]; if (!gp) { if (!shut) wait = false; return all; }
    if (!shut && gp.axes.slice(0, 2).every((v) => Math.abs(v) < 0.12)) wait = false;
    return wait ? [{ axes: [0, 0], buttons: [...gp.buttons].map((b, i) => i === 1 ? b : { pressed: false, value: 0 }) }] : all;
  } });
  let opened = false, asked = false;
  // โลโก้เต็ม → พุ่งทะลุเข้าหน้าขับ · คีย์/จอยใช้ได้เมื่อเห็นภาพข้างหลังแล้ว
  function finish(tone, text, full) {
    if (opened) return; opened = true;
    mark.tone(tone); mark.say(text); mark.level(full, 9);
    setTimeout(mark.burst, 260);
    setTimeout(() => {
      box.classList.add("open"); mark.through(() => box.remove());
      setTimeout(() => { root.classList.add("arrived"); root.classList.remove("arriving"); }, matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 560);   // แผงเลื่อนเข้าตอนโลโก้เปิดเห็นภาพกล้อง
      setTimeout(() => root.classList.remove("from-web", "arrived"), 2400);
      setTimeout(() => { shut = false; window.removeEventListener("keydown", guard, true); }, 700);
    }, Math.max(tone === "ok" ? 620 : 1300, 900 - (performance.now() - t0)));
  }
  window.addEventListener("mrc:ev", (e) => {
    const d = e.detail; if (opened) return;
    if (d.t === "hello" && !asked) { asked = true; mark.tone("link"); mark.level(0.93); mark.say("ต่อ Pi แล้ว รอบอร์ด ESP32"); setTimeout(() => finish("warn", "ต่อ Pi แล้ว แต่บอร์ด ESP32 ไม่ตอบ", 1), 1400); }
    if (d.t === "sys" && d.link && d.link.alive) finish("ok", "ต่อหุ่นแล้ว", 1);
  });
  setTimeout(() => { if (!asked) finish("bad", "ยังต่อหุ่นไม่ได้", 0.3); }, 2600);     // ต่อไม่ได้ก็เปิดให้เห็นสถานะ ไม่ค้างหน้าโหลด
})();
