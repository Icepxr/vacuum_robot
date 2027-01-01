// ทดสอบแกนความปลอดภัยและผังขาของ ARIA R7_v2 บนคอม (ไม่ต้องมีบอร์ด)
//   g++ -std=c++17 -Wall -Wextra -I src/aria_r7 test/host_r7_safety.cpp -o /tmp/r7 && /tmp/r7
#include <cstdio>
#include <cstdlib>
#include "pins_r7.h"
#include "safety_core.h"
using namespace r7;

static int fails = 0, checks = 0;
#define CHECK(c) do { ++checks; if (!(c)) { ++fails; printf("  FAIL บรรทัด %d: %s\n", __LINE__, #c); } } while (0)

struct Rig {
  SafetyCore core; In in; Out o; uint32_t now;
  bool linkUp = true, tapeUp = true;
  explicit Rig(Cfg c = Cfg(), uint32_t t0 = 5000) : core(c), now(t0) {
    in.estopOk = true; in.vbat = 16.0f; in.switchOn = true; in.linkSeen = true;
  }
  void tick(uint32_t ms = 5) {                    // เดินทีละ 5 ms
    for (uint32_t t = 0; t < ms; t += 5) {
      now += 5;
      if (linkUp) in.linkMs = now;
      if (tapeUp) in.tapeReadMs = now;
      o = core.step(in, now);
      in.arm = in.disarm = in.ackTape = false;
      // ต้องจริงเสมอ: แปรงหมุนกับเสาขยับไม่เกิดพร้อมกัน
      if (o.brush && lastLift && o.liftUs != lastLift) { ++fails; printf("  FAIL แปรงกับเสาพร้อมกัน\n"); }
      lastLift = o.liftUs;
    }
  }
  int lastLift = 0;
  void arm() { tick(600); in.arm = true; tick(); }
  void drive(int l, int r) { in.wheelL = l; in.wheelR = r; }
  bool dead() const { return !o.wheelL && !o.wheelR && !o.blower && !o.brush; }
};

static void boot() {
  puts("เปิดเครื่อง: ทุกอย่างดับ ไม่ขยับเสาเอง ค้างไฟไว้ และไม่ขับจนกว่าจะปลดล็อก");
  Rig r; r.drive(300, 300); r.in.blower = 500; r.in.liftUs = 1500; r.tick(1000);
  CHECK(r.dead()); CHECK(r.o.hold); CHECK(r.o.liftUs == 0); CHECK(r.o.state == State::DISARMED);
  r.in.arm = true; r.tick(); CHECK(r.o.state == State::DISARMED);          // คำสั่งค้างไม่เป็น 0 → ไม่ยอมปลด
  r.drive(0, 0); r.in.blower = 0; r.in.arm = true; r.tick(); CHECK(r.o.state == State::RUN);
  r.drive(300, 250); r.tick(); CHECK(r.o.wheelL == 300 && r.o.wheelR == 250);
}

static void estop() {
  puts("ปุ่มฉุกเฉิน: หยุดในรอบเดียว ค้าง และต้องสั่งปลดเอง");
  Cfg c; c.foldUs = 600; Rig r(c); r.arm();
  r.in.liftUs = 1400; r.tick(1000); r.in.blower = 500; r.tick(1100); r.in.brush = 400; r.drive(300, 300); r.tick(20);
  CHECK(!r.dead() && r.o.brush == 400 && r.o.wheelL == 300 && r.o.blower == 500);
  r.in.estopOk = false; r.tick();
  CHECK(r.dead()); CHECK(r.o.state == State::ESTOP);
  const int before = r.o.liftUs; r.tick(600); CHECK(r.o.liftUs < before && r.o.liftUs > 600);   // พับช้าๆ
  r.tick(3000); CHECK(r.o.liftUs == 600);
  r.in.arm = true; r.tick(); CHECK(r.o.state == State::ESTOP);              // ยังกดอยู่
  r.in.estopOk = true; r.tick(2000); CHECK(r.o.state == State::ESTOP && r.dead());   // ปล่อยปุ่ม ≠ วิ่งต่อ
  r.in.arm = true; r.tick(); CHECK(r.o.state == State::ESTOP);              // คำสั่งขับยังค้าง
  r.drive(0, 0); r.in.blower = r.in.brush = 0; r.in.arm = true; r.tick(); CHECK(r.o.state == State::RUN);
  puts("ปุ่มฉุกเฉิน: หน้าสัมผัสเด้งตอนปล่อย ปลดไม่ได้จนกว่าจะนิ่ง");
  r.in.estopOk = false; r.tick();
  for (int i = 0; i < 20; ++i) { r.in.estopOk = i & 1; r.in.arm = true; r.tick(50); CHECK(r.o.state == State::ESTOP); }
  puts("ปุ่มฉุกเฉิน: ไม่รู้ตำแหน่งพับ → ค้างตำแหน่งเดิม");
  Rig q; q.arm(); q.in.liftUs = 1400; q.tick(50); q.in.estopOk = false; q.tick(3000); CHECK(q.o.liftUs == 1400);
}

static void tape() {
  puts("เทปหน้า: เบรก แล้วถอยได้อย่างเดียว ช้า และต้องยืนยันก่อนไปต่อ");
  Rig r; r.arm(); r.drive(300, 300); r.tick(50);
  r.in.tapeFront = true; r.tick(); CHECK(r.o.wheelL == 0 && r.o.wheelR == 0 && r.o.state == State::TAPE);
  r.drive(-300, -300); r.tick(150); CHECK(r.o.wheelL == 0);
  r.tick(100); CHECK(r.o.wheelL == -200 && r.o.wheelR == -200);
  r.drive(200, 200); r.tick(); CHECK(r.o.wheelL == 0);
  r.drive(-200, 200); r.tick(); CHECK(r.o.wheelL == 0 && r.o.wheelR == 0);  // หมุนอยู่กับที่
  r.in.tapeFront = false; r.drive(200, 200); r.tick(500); CHECK(r.o.wheelL == 0);      // พ้นแล้วแต่ยังไม่ยืนยัน
  r.in.ackTape = true; r.tick(); CHECK(r.o.state == State::RUN);
  puts("เทปหลัง: เดินหน้าได้อย่างเดียว · โดนทั้งหน้าและหลังไปไหนไม่ได้");
  r.in.tapeRear = true; r.drive(-200, -200); r.tick(300); CHECK(r.o.wheelL == 0);
  r.drive(100, 100); r.tick(); CHECK(r.o.wheelL == 100);
  r.in.tapeFront = true; r.tick(); CHECK(r.o.wheelL == 0);
  r.drive(-100, -100); r.tick(); CHECK(r.o.wheelL == 0);
  puts("เทป: ยืนยันทั้งที่ยังทับเทปไม่ผ่าน");
  r.in.ackTape = true; r.tick(); CHECK(r.o.state == State::TAPE);
  puts("เซนเซอร์เทปเงียบ: หยุดล้อทั้งสองทิศภายใน 35 ms");
  Rig q; q.arm(); q.drive(300, 300); q.tick(50); q.tapeUp = false; q.tick(35);
  CHECK(q.o.wheelL == 0 && q.o.state == State::TAPE);
  q.drive(-100, -100); q.tick(500); CHECK(q.o.wheelL == 0);
  q.in.ackTape = true; q.tick(); CHECK(q.o.state == State::TAPE);
  q.tapeUp = true; q.tick(200); q.in.ackTape = true; q.tick(); CHECK(q.o.state == State::RUN);
}

static void battery() {
  puts("แบต: 15.2 V เตือนอย่างเดียว · ตกชั่วขณะไม่หยุด · ต่ำกว่า 14.0 V นาน 1 s หยุดและค้าง");
  Rig r; r.arm(); r.drive(300, 300); r.in.vbat = 15.1f; r.tick(3000);
  CHECK(r.o.battWarn && r.o.wheelL == 300);
  r.in.vbat = 15.4f; r.tick(); CHECK(r.o.battWarn);                         // ยังไม่พ้น hysteresis
  r.in.vbat = 15.6f; r.tick(); CHECK(!r.o.battWarn);
  r.in.vbat = 13.5f; r.tick(900); CHECK(r.o.wheelL == 300);
  r.in.vbat = 15.0f; r.tick(50); r.in.vbat = 13.9f; r.tick(900); CHECK(r.o.wheelL == 300);
  r.tick(200); CHECK(r.dead() && r.o.state == State::LOW_BATT);
  r.in.vbat = 16.5f; r.drive(0, 0); r.tick(2000); r.in.arm = true; r.tick(); CHECK(r.o.state == State::LOW_BATT);
  puts("แบต: กดปุ่มฉุกเฉินแล้วปล่อย ต้องไม่ล้างสถานะแบตต่ำ");
  r.in.estopOk = false; r.tick(100); r.in.estopOk = true; r.tick(1000); r.in.arm = true; r.tick();
  CHECK(r.o.state == State::LOW_BATT);
}

static void link() {
  puts("Pi เงียบเกิน 300 ms: หยุด และต้องปลดล็อกใหม่แม้ลิงก์กลับมา");
  Rig r; r.arm(); r.drive(300, 300); r.tick(50);
  r.linkUp = false; r.tick(295); CHECK(r.o.wheelL == 300);
  r.tick(15); CHECK(r.dead() && r.o.state == State::LINK_LOST);
  r.linkUp = true; r.tick(1000); CHECK(r.dead());
  r.drive(0, 0); r.in.arm = true; r.tick(); CHECK(r.o.state == State::RUN);
  puts("เวลา millis() วนกลับเป็น 0 ไม่ทำให้หยุดหรือหลุด");
  Rig w(Cfg(), 0xFFFFFFFFu - 1000u); w.arm(); w.drive(100, 100); w.tick(3000);
  CHECK(w.now < 5000 && w.o.wheelL == 100 && w.o.state == State::RUN);
}

static void obstacle() {
  puts("สิ่งกีดขวาง: ห้ามเฉพาะทิศที่มีของ พ้นแล้วไปต่อได้");
  Rig r; r.arm(); r.drive(200, 200); r.in.obstacleFront = true; r.tick(); CHECK(r.o.wheelL == 0);
  r.drive(-200, -200); r.tick(); CHECK(r.o.wheelL == -200);
  r.in.obstacleRear = true; r.tick(); CHECK(r.o.wheelL == 0);
  r.in.obstacleRear = r.in.obstacleFront = false; r.drive(200, 200); r.tick(); CHECK(r.o.wheelL == 200);
}

static void shutdown() {
  puts("ปิดเครื่อง: หยุดมอเตอร์ รอ Pi บอกว่าเสร็จ แล้วจึงปล่อยไฟ");
  Rig r; r.arm(); r.drive(300, 300); r.tick(50); r.in.switchOn = false; r.tick(50);
  CHECK(r.o.state == State::RUN); r.in.switchOn = true; r.tick(10); r.in.switchOn = false; r.tick(110);
  CHECK(r.dead() && r.o.askPiShutdown && r.o.hold);
  r.in.switchOn = true; r.tick(8000); CHECK(r.o.hold && r.o.state == State::SHUTDOWN);
  r.linkUp = false; r.in.piDone = true; r.tick(2400); CHECK(r.o.hold); r.tick(200); CHECK(!r.o.hold && r.dead());
  puts("ปิดเครื่อง: DONE ค้าง HIGH แต่แรกไม่ตัดไฟก่อนเวลา ใช้เวลาหมดอายุ 60 s แทน");
  Rig q; q.in.piDone = true; q.tick(100); q.in.switchOn = false; q.tick(200);
  q.tick(30000); CHECK(q.o.hold); q.tick(31000); CHECK(!q.o.hold);
  puts("ปิดเครื่อง: DONE ก่อนสั่งปิดไม่มีผล · เสียบ USB โดยสวิตช์ไม่เคยติดไม่ปิดเอง");
  Rig s; s.in.switchOn = false; s.in.piDone = true; s.tick(5000); CHECK(s.o.hold && s.o.state == State::DISARMED);
}

static void interlock() {
  puts("กระแสออกตัว: ล้อกับมอเตอร์ดูดออกห่างกัน 1 s · เสากับแปรงไม่ทำงานพร้อมกัน");
  Rig r; r.arm(); r.in.blower = 500; r.drive(300, 300); r.tick(); CHECK(r.o.blower == 500 && r.o.wheelL == 0);
  r.tick(900); CHECK(r.o.wheelL == 0); r.tick(150); CHECK(r.o.wheelL == 300);
  Rig q; q.arm(); q.drive(300, 300); q.tick(); q.in.blower = 500; q.tick(900); CHECK(q.o.blower == 0);
  q.tick(150); CHECK(q.o.blower == 500 && q.o.wheelL == 300);
  q.in.liftUs = 1000; q.tick(1000); q.in.brush = 400; q.tick(50); CHECK(q.o.brush == 400);
  q.in.liftUs = 1400; q.tick(); CHECK(q.o.brush == 0 && q.o.liftUs == 1000);
  q.tick(290); CHECK(q.o.liftUs == 1000); q.tick(200); CHECK(q.o.liftUs > 1000 && q.o.brush == 0);
  q.tick(1500); CHECK(q.o.liftUs == 1400 && q.o.brush == 400);
}

// สุ่มเหตุการณ์แล้วตรวจกติกาที่ต้องจริงทุกรอบ
static void fuzz() {
  puts("สุ่ม 200 รอบ รอบละ 100 s: กติกาหลักต้องจริงทุก 5 ms");
  srand(7); long runTicks = 0;
  for (int k = 0; k < 200; ++k) {
    Cfg c; c.foldUs = 600; Rig r(c);
    for (int i = 0; i < 20000; ++i) {
      const int e = rand() % 4000;
      if (e < 4) r.in.estopOk = false; else if (e < 40) r.in.estopOk = true;
      else if (e < 44) r.linkUp = false; else if (e < 80) r.linkUp = true;
      else if (e < 84) r.tapeUp = false; else if (e < 120) r.tapeUp = true;
      else if (e < 126) r.in.tapeFront = true; else if (e < 132) r.in.tapeRear = true;
      else if (e < 170) r.in.tapeFront = r.in.tapeRear = false;
      else if (e < 250) r.drive(rand() % 601 - 300, rand() % 601 - 300); else if (e < 300) r.drive(0, 0);
      else if (e < 320) r.in.blower = 500; else if (e < 360) r.in.blower = 0;
      else if (e < 380) r.in.brush = 400; else if (e < 420) r.in.brush = 0;
      else if (e < 430) r.in.liftUs = 600 + rand() % 1200;
      else if (e < 500) r.in.arm = true; else if (e < 560) r.in.ackTape = true;
      const State before = r.core.state(); const bool armed = r.in.arm;
      r.tick();
      const Out& o = r.o; const bool moving = o.wheelL || o.wheelR;
      bool ok = true;
      if (!r.in.estopOk) ok &= r.dead();
      if (!r.linkUp && r.now - r.in.linkMs > 300) ok &= r.dead();
      if (r.now - r.in.tapeReadMs > 30) ok &= !moving;
      if (r.in.tapeFront) ok &= o.wheelL <= 0 && o.wheelR <= 0;
      if (r.in.tapeRear) ok &= o.wheelL >= 0 && o.wheelR >= 0;
      if (o.state != State::RUN && o.state != State::TAPE) ok &= r.dead();
      // ออกจากสถานะหยุดไปวิ่งได้ทางเดียวคือสั่งปลด
      if ((o.state == State::RUN || o.state == State::TAPE) && before != State::RUN && before != State::TAPE) ok &= armed;
      runTicks += moving;
      if (!ok) { ++fails; printf("  FAIL fuzz รอบ %d ช่วง %d สถานะ %s\n", k, i, stateName(o.state)); return; }
      ++checks;
    }
  }
  CHECK(runTicks > 100000);            // ยืนยันว่าสุ่มแล้วได้วิ่งจริง ไม่ใช่ผ่านเพราะหยุดอยู่ตลอด
  printf("  ล้อหมุนจริง %ld จาก 4000000 ช่วง\n", runTicks);
}

int main() {
  static_assert(N_PINS == 25, "");
  boot(); estop(); tape(); battery(); link(); obstacle(); shutdown(); interlock(); fuzz();
  printf("%s: %d ข้อ ผิด %d\n", fails ? "ไม่ผ่าน" : "ผ่าน", checks, fails);
  return fails != 0;
}
