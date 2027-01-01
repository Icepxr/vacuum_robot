#pragma once
// safety_core.h — แกนตัดสินใจเรื่องความปลอดภัยของ ARIA R7_v2 (ไม่ขึ้นกับ Arduino ทดสอบบนคอมได้)
// ทดสอบ: g++ -std=c++17 -I src/aria_r7 test/host_r7_safety.cpp -o /tmp/r7 && /tmp/r7
//
// กติกาเดียว: ทุกคำสั่งขับต้องผ่าน step() และค่าที่ส่งเข้าขาจริงต้องมาจาก Out เท่านั้น
// ลำดับความสำคัญ: ปุ่มฉุกเฉิน > ปิดเครื่อง > แบต > ลิงก์ Pi > เทปดำ > สิ่งกีดขวาง > คำสั่ง
//   (สี่ตัวแรกสั่งทุกมอเตอร์เป็น 0 เหมือนกัน ลำดับจึงมีผลแค่ว่ารายงานสาเหตุไหนและต้องปลดอย่างไร)
// ที่มาและป้ายความมั่นใจของตัวเลข: 08_การคำนวณ/70_ผังขาและระบบหยุด_ESP32_R7_v2.md
#include <stdint.h>

namespace r7 {

struct Cfg {
  // ปุ่มฉุกเฉิน
  uint32_t estopReleaseMs = 500;    // ปุ่มต้องปล่อยนิ่งเท่านี้ก่อนยอมให้ปลดล็อก
  // ลิงก์
  uint32_t linkTimeoutMs = 300;
  // แบต (แรงดันรวมทั้งแพ็ค)
  float vWarn = 15.2f, vFault = 14.0f, vHyst = 0.3f;
  uint32_t lowHoldMs = 1000;        // ต้องต่ำต่อเนื่อง กันแรงดันตกชั่วขณะตอนมอเตอร์ออกตัว
  // เทป
  uint32_t tapeStaleMs = 30;        // อ่านเซนเซอร์เทปไม่ได้นานเท่านี้ = หยุดล้อ
  uint32_t tapeBrakeMs = 200;       // เบรกนิ่งก่อนยอมให้ถอยหนี
  uint32_t tapeClearMs = 100;       // ต้องพ้นเทปต่อเนื่องเท่านี้ก่อนปลด
  int escapeLimit = 200;            // เพดานความเร็วตอนถอยหนี (หน่วยเดียวกับคำสั่งล้อ)
  // กันกระแสออกตัวซ้อนกัน
  uint32_t startGapMs = 1000;       // ล้อ ↔ มอเตอร์ดูด
  uint32_t liftBrushGapMs = 300;    // แปรงหยุดแล้วรอเท่านี้ก่อนขยับเสา และกลับกัน
  // เสา
  int foldUs = 0;                   // ตำแหน่งพับ · 0 = ยังไม่ได้วัดของจริง → ค้างตำแหน่งเดิมแทนการพับ
  float liftRateUsPerMs = 0.417f;   // 10 µs ต่อ 24 ms (C66)
  // ปิดเครื่อง
  uint32_t senseOffMs = 100;        // สวิตช์ต้องดับต่อเนื่อง กันหน้าสัมผัสเด้ง
  uint32_t doneHoldMs = 500;        // DONE ต้อง HIGH ต่อเนื่อง
  uint32_t doneMarginMs = 2000;     // เผื่อหลัง DONE
  uint32_t shutdownTimeoutMs = 60000;
};

enum class State : uint8_t { DISARMED, RUN, TAPE, LINK_LOST, LOW_BATT, SHUTDOWN, ESTOP, OFF };

inline const char* stateName(State s) {
  static const char* const n[] = {"DISARMED", "RUN", "TAPE", "LINK_LOST", "LOW_BATT", "SHUTDOWN", "ESTOP", "OFF"};
  return n[(int)s];
}

struct In {
  bool estopOk = false;             // true = วงจรปุ่มปกติ
  float vbat = 0;
  bool tapeFront = false, tapeRear = false;
  uint32_t tapeReadMs = 0;          // เวลาที่อ่านเซนเซอร์เทปสำเร็จล่าสุด
  bool obstacleFront = false, obstacleRear = false;
  uint32_t linkMs = 0;              // เวลาที่ได้เฟรมถูกต้องล่าสุด
  bool linkSeen = false;
  bool switchOn = false;            // สวิตช์ใต้จอ
  bool piDone = false;
  // คำสั่งครั้งเดียว: true เฉพาะรอบที่ได้รับ
  bool arm = false, disarm = false, ackTape = false;
  // คำสั่งค้าง
  int wheelL = 0, wheelR = 0;
  int blower = 0, brush = 0;
  int liftUs = 0, tiltUs = 0;       // 0 = ยังไม่สั่ง
};

struct Out {
  int wheelL = 0, wheelR = 0;       // 0 = เบรก
  int blower = 0, brush = 0;
  int liftUs = 0, tiltUs = 0;       // 0 = ไม่ส่งสัญญาณ
  bool hold = true;
  bool askPiShutdown = false;
  bool battWarn = false;
  State state = State::DISARMED;
};

class SafetyCore {
 public:
  explicit SafetyCore(const Cfg& c = Cfg()) : c_(c) {}

  State state() const { return st_; }

  // เหตุผลที่ยังปลดล็อกไม่ได้ · nullptr = ปลดได้
  const char* armBlock(const In& in, uint32_t now) const {
    if (st_ == State::SHUTDOWN || st_ == State::OFF) return "SHUTDOWN";
    if (st_ == State::LOW_BATT) return "LOW_BATT";
    if (!in.estopOk || !okSeen_ || now - okSince_ < c_.estopReleaseMs) return "ESTOP";
    if (in.vbat < c_.vFault + c_.vHyst) return "VBAT";
    if (!linkOk(in, now)) return "LINK";
    if (now - in.tapeReadMs > c_.tapeStaleMs) return "TAPE_SENSOR";
    if (in.wheelL || in.wheelR || in.blower || in.brush) return "CMD_NOT_ZERO";
    return nullptr;
  }

  Out step(const In& in, uint32_t now) {
    if (!started_) { started_ = true; lastMs_ = now; }
    const uint32_t dt = now - lastMs_;
    lastMs_ = now;

    trackInputs(in, now);
    transition(in, now);
    return outputs(in, now, dt);
  }

 private:
  bool linkOk(const In& in, uint32_t now) const { return in.linkSeen && now - in.linkMs <= c_.linkTimeoutMs; }

  void trackInputs(const In& in, uint32_t now) {
    if (!in.estopOk) okSeen_ = false;
    else if (!okSeen_) { okSeen_ = true; okSince_ = now; }

    if (in.vbat >= c_.vFault) lowSeen_ = false;
    else if (!lowSeen_) { lowSeen_ = true; lowSince_ = now; }

    if (in.vbat < c_.vWarn) warn_ = true;
    else if (in.vbat >= c_.vWarn + c_.vHyst) warn_ = false;

    if (in.switchOn) { wasOn_ = true; offSeen_ = false; }
    else if (!offSeen_) { offSeen_ = true; offSince_ = now; }

    // อ่านเซนเซอร์ไม่ได้ถือว่ายังไม่พ้นเทป
    const bool stale = now - in.tapeReadMs > c_.tapeStaleMs;
    if (in.tapeFront) tapeF_ = true;
    if (in.tapeRear) tapeR_ = true;
    if (in.tapeFront || in.tapeRear || stale) clearSeen_ = false;
    else if (!clearSeen_) { clearSeen_ = true; clearSince_ = now; }
    tapeStale_ = stale;
  }

  void enter(State s, uint32_t now) { st_ = s; stMs_ = now; }

  void transition(const In& in, uint32_t now) {
    if (st_ == State::OFF) return;

    // ปิดเครื่องแล้วย้อนไม่ได้ เพราะ Pi เริ่มปิดไปแล้ว · ปุ่มฉุกเฉินไม่ขัดจังหวะ เพราะมอเตอร์เป็น 0 อยู่แล้ว
    if (st_ == State::SHUTDOWN) {
      if (!in.piDone) { doneLow_ = true; doneHigh_ = false; }
      else if (doneLow_ && !doneHigh_) { doneHigh_ = true; doneSince_ = now; }   // ต้องเห็น LOW ก่อน กันสายค้าง HIGH
      const bool done = doneHigh_ && now - doneSince_ >= c_.doneHoldMs + c_.doneMarginMs;
      if (done || now - stMs_ >= c_.shutdownTimeoutMs) enter(State::OFF, now);
      return;
    }
    // สวิตช์ดับ: ต้องเคยเห็นติดก่อน ไม่งั้นเสียบ USB บนโต๊ะแล้วจะเข้าโหมดปิดเครื่องเอง
    if (wasOn_ && offSeen_ && now - offSince_ >= c_.senseOffMs) {
      doneLow_ = doneHigh_ = false;
      enter(State::SHUTDOWN, now);
      return;
    }
    if (!in.estopOk) { lowLatched_ |= (st_ == State::LOW_BATT); enter(State::ESTOP, now); return; }
    if (lowLatched_ || (lowSeen_ && now - lowSince_ >= c_.lowHoldMs)) {
      lowLatched_ = true;
      if (st_ != State::LOW_BATT) enter(State::LOW_BATT, now);
      return;                                   // ปลดได้ด้วยการรีบูตเท่านั้น
    }
    if (in.disarm && (st_ == State::RUN || st_ == State::TAPE)) { enter(State::DISARMED, now); return; }

    if ((st_ == State::RUN || st_ == State::TAPE) && !linkOk(in, now)) { enter(State::LINK_LOST, now); return; }

    if (st_ == State::DISARMED || st_ == State::ESTOP || st_ == State::LINK_LOST) {
      if (in.arm && armBlock(in, now) == nullptr) {
        enter(State::RUN, now);
        tapeF_ = in.tapeFront; tapeR_ = in.tapeRear;
      } else return;
    }
    if (st_ == State::RUN) {
      if (in.tapeFront || in.tapeRear || tapeStale_) {
        tapeF_ = in.tapeFront; tapeR_ = in.tapeRear;
        enter(State::TAPE, now);
      }
    } else if (st_ == State::TAPE) {
      if (in.ackTape && clearSeen_ && now - clearSince_ >= c_.tapeClearMs) enter(State::RUN, now);
    }
  }

  static int lim(int v, int lo, int hi) { return v < lo ? lo : (v > hi ? hi : v); }

  Out outputs(const In& in, uint32_t now, uint32_t dt) {
    Out o;
    o.state = st_;
    o.battWarn = warn_;
    o.hold = st_ != State::OFF;
    o.askPiShutdown = st_ == State::SHUTDOWN;

    const bool live = st_ == State::RUN || st_ == State::TAPE;
    int wl = 0, wr = 0, bl = 0, br = 0;
    if (live) {
      wl = in.wheelL; wr = in.wheelR;
      bl = in.blower > 0 ? in.blower : 0;
      br = in.brush > 0 ? in.brush : 0;
      if (st_ == State::TAPE) limitTape(wl, wr, now);
      if (in.obstacleFront) limitForward(wl, wr);
      if (in.obstacleRear) limitReverse(wl, wr);
    }

    // ── ออกตัวห่างกัน: มอเตอร์ดูดได้ไปก่อนถ้าสั่งพร้อมกัน ──
    const bool wheelsWere = wheelOn_, blowerWas = blowerOn_;
    if (bl && !blowerWas && wheelStartSeen_ && now - wheelStart_ < c_.startGapMs) bl = 0;
    if (bl && !blowerWas) { blowerStart_ = now; blowerStartSeen_ = true; }
    blowerOn_ = bl != 0;
    if ((wl || wr) && !wheelsWere && blowerStartSeen_ && now - blowerStart_ < c_.startGapMs) wl = wr = 0;
    if ((wl || wr) && !wheelsWere) { wheelStart_ = now; wheelStartSeen_ = true; }
    wheelOn_ = wl || wr;

    // ── เสากับแปรงใช้ราง 6 V เดียวกัน ห้ามทำงานพร้อมกัน ──
    int target = liftPos_ > 0 ? (int)(liftPos_ + 0.5f) : 0;
    if (live) { if (in.liftUs > 0) target = in.liftUs; }
    else if (st_ != State::DISARMED && c_.foldUs > 0 && liftPos_ > 0) target = c_.foldUs;   // ไม่เคยสั่งเสา = ไม่รู้ตำแหน่ง ไม่ขยับ
    const bool wantLift = target > 0 && (liftPos_ <= 0 || target != (int)(liftPos_ + 0.5f));
    if (wantLift || (liftMoveSeen_ && now - liftMove_ < c_.liftBrushGapMs)) br = 0;
    if (br) { brushMs_ = now; brushSeen_ = true; }
    if (wantLift && !(brushSeen_ && now - brushMs_ < c_.liftBrushGapMs)) {
      liftMove_ = now; liftMoveSeen_ = true;
      if (liftPos_ <= 0) liftPos_ = (float)target;      // คำสั่งแรก: ไม่รู้ตำแหน่งจริง จึงไล่ช้าๆ ไม่ได้
      else {
        const float d = c_.liftRateUsPerMs * (float)dt, e = (float)target - liftPos_;
        liftPos_ = (e > d) ? liftPos_ + d : (e < -d) ? liftPos_ - d : (float)target;
      }
    }
    if (live && in.tiltUs > 0) tilt_ = in.tiltUs;

    o.wheelL = wl; o.wheelR = wr; o.blower = bl; o.brush = br;
    o.liftUs = liftPos_ > 0 ? (int)(liftPos_ + 0.5f) : 0;
    o.tiltUs = tilt_;
    if (st_ == State::OFF) o.liftUs = o.tiltUs = 0;
    return o;
  }

  static void limitForward(int& l, int& r) { if (l > 0 || r > 0) l = r = 0; }
  static void limitReverse(int& l, int& r) { if (l < 0 || r < 0) l = r = 0; }

  // เทป: เบรกก่อน แล้วยอมเฉพาะทิศที่หนีออกจากเทป · ห้ามหมุนอยู่กับที่ เพราะหัวหรือท้ายจะกวาดข้ามเทป
  void limitTape(int& l, int& r, uint32_t now) const {
    if (now - stMs_ < c_.tapeBrakeMs || tapeStale_) { l = r = 0; return; }
    // ยังไม่รู้ว่าโดนฝั่งไหน (เข้ามาเพราะเซนเซอร์เงียบ) ก็ไม่ให้ไปทั้งสองทิศ
    if (!tapeF_ && !tapeR_) { l = r = 0; return; }
    if (tapeF_) limitForward(l, r);
    if (tapeR_) limitReverse(l, r);
    l = lim(l, -c_.escapeLimit, c_.escapeLimit);
    r = lim(r, -c_.escapeLimit, c_.escapeLimit);
  }

  Cfg c_;
  State st_ = State::DISARMED;
  uint32_t stMs_ = 0, lastMs_ = 0;
  bool started_ = false;
  bool okSeen_ = false;  uint32_t okSince_ = 0;
  bool lowSeen_ = false; uint32_t lowSince_ = 0;
  bool lowLatched_ = false, warn_ = false;
  bool wasOn_ = false, offSeen_ = false; uint32_t offSince_ = 0;
  bool doneLow_ = false, doneHigh_ = false; uint32_t doneSince_ = 0;
  bool tapeF_ = false, tapeR_ = false, tapeStale_ = false;
  bool clearSeen_ = false; uint32_t clearSince_ = 0;
  bool wheelOn_ = false, blowerOn_ = false;
  bool wheelStartSeen_ = false, blowerStartSeen_ = false;
  uint32_t wheelStart_ = 0, blowerStart_ = 0;
  float liftPos_ = 0; int tilt_ = 0;
  bool liftMoveSeen_ = false, brushSeen_ = false;
  uint32_t liftMove_ = 0, brushMs_ = 0;
};

}  // namespace r7
