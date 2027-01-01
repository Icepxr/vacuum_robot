// เฟิร์มแวร์ ESP32-S3 ของ ARIA R7_v2 — รุ่นแรก: ผังขา + ระบบหยุด (ยังไม่เคยแฟลชหรือทดสอบบนบอร์ดจริง)
// มีแล้ว: ค้างไฟ/ปิดเครื่อง ปุ่มฉุกเฉิน เทป แบต ระยะ HC-SR04 ลิงก์ Pi และขับทุกขาออกผ่าน SafetyCore
// ยังไม่มี: encoder, PID ล้อ, BMI160, odometry — คำสั่งล้อตอนนี้เป็น duty ‰ ไม่ใช่ mm/s
//
// รับจาก Pi (UART 115200 · "$<body>*CC" CRC8 เดียวกับ src/robot/comm_codec.h):
//   $H            heartbeat (เฟรมถูกต้องทุกชนิดนับเป็น heartbeat ด้วย)
//   $ARM  $DIS    ปลดล็อก / ล็อก         $ACK   ยืนยันว่าพ้นเทปแล้ว
//   $V,l,r        ล้อ ‰ (−1000..1000) ต้องส่งซ้ำภายใน 300 ms
//   $B,ดูด,แปรง   ‰ (0..1000)            $S,เสา,กล้อง   µs
// ส่งไป Pi: #HI,... ตอนบูต · #ST,... ทุก 100 ms · #OFF ทุก 500 ms เมื่อต้องการให้ Pi ปิดเครื่อง
#include <Arduino.h>
#include <Wire.h>
#include "../robot/comm_codec.h"
#include "../robot/wdt.h"
#include "pins_r7.h"
#include "safety_core.h"
using namespace r7;

constexpr int FW_PROTO = 1;
// ── ค่าที่ต้องวัดของจริงก่อนเชื่อ (ไฟล์ 70) ──
constexpr bool  TAPE_BLACK_LEVEL = HIGH;      // ⚠ ระดับขา DO ตอนเห็นสีดำ ยังไม่ได้วัดโมดูลจริง
constexpr float VBAT_MULT = 6.0f;             // R112 = 30k · ต้องเทียบมัลติมิเตอร์
constexpr int   OBST_FRONT_MM = 150, OBST_REAR_MM = 150;
constexpr int   SERVO_MIN_US = 500, SERVO_MAX_US = 2500;
// ────────────────────────────────────────────
constexpr uint32_t SENSE_ON_MV = 1000;
constexpr uint32_t CMD_FRESH_MS = 300;
constexpr uint32_t BRAKE_HOLD_MS = 500;       // เบรกเท่านี้หลังล้อเป็น 0 แล้วค่อยปล่อยขา
constexpr int MOTOR_HZ = 20000, MOTOR_BITS = 11, MOTOR_MAX = (1 << MOTOR_BITS) - 1;
constexpr int BRUSH_HZ = 20000, BRUSH_BITS = 10, BRUSH_MAX = (1 << BRUSH_BITS) - 1;
constexpr int SERVO_HZ = 50, SERVO_BITS = 14;

static SafetyCore core;
static In in;
static Out out;
static uint32_t vMs = 0;
static bool ready = true;

// ── ขาออก ───────────────────────────────────────
static void wheel(int p1, int p2, int pm, bool brake) {
  if (pm == 0) { const int d = brake ? MOTOR_MAX : 0; ledcWrite(p1, d); ledcWrite(p2, d); return; }
  const int off = (1000 - abs(pm)) * MOTOR_MAX / 1000;      // ขับสลับเบรก แบบเดียวกับ motor.cpp (C51)
  ledcWrite(p1, pm > 0 ? MOTOR_MAX : off);
  ledcWrite(p2, pm > 0 ? off : MOTOR_MAX);
}

static void servo(int pin, int us, bool& attached) {
  if (us <= 0) { if (attached) { ledcDetach(pin); pinMode(pin, OUTPUT); digitalWrite(pin, LOW); attached = false; } return; }
  if (!attached) { attached = ledcAttach(pin, SERVO_HZ, SERVO_BITS); if (!attached) return; }
  ledcWrite(pin, (uint32_t)us * (1u << SERVO_BITS) / (1000000u / SERVO_HZ));
}

static void apply(const Out& o, uint32_t now) {
  static uint32_t movedMs = 0;
  static bool moved = false;
  static bool liftOn = false, tiltOn = false;
  if (o.wheelL || o.wheelR) { movedMs = now; moved = true; }
  const bool brake = moved && now - movedMs < BRAKE_HOLD_MS;
  wheel(PIN_ML_IN1, PIN_ML_IN2, o.wheelL, brake);
  wheel(PIN_MR_IN1, PIN_MR_IN2, o.wheelR, brake);
  ledcWrite(PIN_BLOWER, o.blower * MOTOR_MAX / 1000);
  ledcWrite(PIN_BRUSH, o.brush * BRUSH_MAX / 1000);
  servo(PIN_SERVO_LIFT, o.liftUs, liftOn);
  servo(PIN_SERVO_TILT, o.tiltUs, tiltOn);
  digitalWrite(PIN_HOLD, o.hold ? HIGH : LOW);
}

// ── HC-SR04 3 ตัว ยิงพร้อมกัน จับเวลาด้วย interrupt ──
struct Echo { volatile uint32_t rise = 0, width = 0; int pin; };
static Echo echo[3];
static void IRAM_ATTR onEcho(void* a) {
  Echo* e = (Echo*)a;
  const uint32_t t = micros();
  if (digitalRead(e->pin)) e->rise = t; else if (e->rise) e->width = t - e->rise;
}
static int distMm[3] = {-1, -1, -1};                        // ซ้ายหน้า ขวาหน้า หลัง · −1 = ไม่มีเสียงสะท้อน
static void sonar(uint32_t now) {
  static uint32_t last = 0;
  if (now - last < 70) return;                              // > 60 ms ตามสเปก HC-SR04
  last = now;
  for (int i = 0; i < 3; ++i) {
    const uint32_t w = echo[i].width;
    distMm[i] = (w > 0 && w < 25000) ? (int)(w * 10 / 58) : -1;
    echo[i].rise = 0; echo[i].width = 0;
  }
  digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(12); digitalWrite(PIN_TRIG, LOW);
  auto near = [](int d, int lim) { return d >= 0 && d < lim; };
  in.obstacleFront = near(distMm[0], OBST_FRONT_MM) || near(distMm[1], OBST_FRONT_MM);
  in.obstacleRear = near(distMm[2], OBST_REAR_MM);
}

// ── เซนเซอร์เทปผ่าน PCF8574P ทุก 5 ms ───────────
static uint8_t tapeBits = 0;                                // FR FL RR RL
static void tapeRead(uint32_t now) {
  static uint32_t last = 0;
  if (now - last < 5) return;
  last = now;
  if (Wire.requestFrom((int)PCF_ADDR, 1) != 1) return;      // อ่านไม่ได้ → tapeReadMs ไม่ขยับ → แกนสั่งหยุดล้อเอง
  const uint8_t v = Wire.read();
  auto black = [v](int bit) { return (((v >> bit) & 1) != 0) == TAPE_BLACK_LEVEL; };
  tapeBits = black(PCF_BIT_FR) << 3 | black(PCF_BIT_FL) << 2 | black(PCF_BIT_RR) << 1 | black(PCF_BIT_RL);
  in.tapeFront = tapeBits & 0b1100;
  in.tapeRear = tapeBits & 0b0011;
  in.tapeReadMs = now;
}

static void analogIn(uint32_t now) {
  static uint32_t last = 0;
  if (now - last < 10) return;
  last = now;
  const float v = analogReadMilliVolts(PIN_VBAT) * VBAT_MULT / 1000.0f;
  in.vbat = in.vbat == 0 ? v : in.vbat + 0.1f * (v - in.vbat);   // กรอง ~100 ms
  in.switchOn = analogReadMilliVolts(PIN_SENSE) > SENSE_ON_MV;
}

// ── ลิงก์ Pi ────────────────────────────────────
static void sendPi(const char* body) {
  char f[128];
  if (mrc::appendCrc(body, f, sizeof f)) { Serial1.print('#'); Serial1.print(f); Serial1.print('\n'); }
}

static void command(const char* s, uint32_t now) {
  int a = 0, b = 0; char extra;
  if (!strcmp(s, "ARM")) in.arm = true;
  else if (!strcmp(s, "DIS")) in.disarm = true;
  else if (!strcmp(s, "ACK")) in.ackTape = true;
  else if (sscanf(s, "V,%d,%d%c", &a, &b, &extra) == 2) {
    in.wheelL = constrain(a, -1000, 1000); in.wheelR = constrain(b, -1000, 1000); vMs = now;
  } else if (sscanf(s, "B,%d,%d%c", &a, &b, &extra) == 2) {
    in.blower = constrain(a, 0, 1000); in.brush = constrain(b, 0, 1000);
  } else if (sscanf(s, "S,%d,%d%c", &a, &b, &extra) == 2) {
    if (a >= SERVO_MIN_US && a <= SERVO_MAX_US) in.liftUs = a;   // นอกช่วง = ไม่เปลี่ยน
    if (b >= SERVO_MIN_US && b <= SERVO_MAX_US) in.tiltUs = b;
  }
}

static void linkRead(uint32_t now) {
  static char buf[64]; static size_t n = 0; static bool skip = false;
  while (Serial1.available()) {
    const char c = Serial1.read();
    if (c == '\n' || c == '\r') {
      if (n && !skip) {
        buf[n] = 0;
        if (buf[0] == '$' && mrc::checkFrame(buf, n)) { in.linkMs = now; in.linkSeen = true; command(buf + 1, now); }
      }
      n = 0; skip = false;
    } else if (n < sizeof buf - 1) buf[n++] = c;
    else skip = true;
  }
  // ลิงก์ยังมีแต่ไม่มีคำสั่งล้อใหม่ = โปรแกรมขับบน Pi ค้าง → ล้อ 0
  if (now - vMs > CMD_FRESH_MS) in.wheelL = in.wheelR = 0;
}

static void report(uint32_t now) {
  static uint32_t last = 0, offMs = 0;
  static State prev = State::OFF;
  if (out.askPiShutdown && now - offMs >= 500) { offMs = now; sendPi("OFF"); }
  if (now - last < 100 && out.state == prev) return;
  last = now; prev = out.state;
  const char* why = core.armBlock(in, now);
  char b[112];
  snprintf(b, sizeof b, "ST,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d", stateName(out.state), why ? why : "-",
           (int)(in.vbat * 1000), out.battWarn, in.estopOk, tapeBits, distMm[0], distMm[1], distMm[2], out.liftUs);
  sendPi(b);
  Serial.println(b);
}

void setup() {
  // 1) ค้างไฟก่อน 2) ขามอเตอร์ทุกขา LOW ก่อนอย่างอื่น (ไฟมอเตอร์มาตั้งแต่เปิดเครื่อง)
  pinMode(PIN_HOLD, OUTPUT); digitalWrite(PIN_HOLD, HIGH);
  for (int p : {PIN_ML_IN1, PIN_ML_IN2, PIN_MR_IN1, PIN_MR_IN2, PIN_BLOWER, PIN_BRUSH, PIN_SERVO_LIFT, PIN_SERVO_TILT, PIN_TRIG}) {
    digitalWrite(p, LOW); pinMode(p, OUTPUT); digitalWrite(p, LOW);
  }
  pinMode(PIN_ESTOP, INPUT_PULLDOWN);                       // สายจากบอร์ดปุ่มขาด = อ่านได้ 0 = หยุด
  pinMode(PIN_PI_DONE, INPUT_PULLDOWN);

  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);                                 // ไม่มีคอมเสียบอยู่ต้องไม่ทำให้ลูปค้าง
  Serial1.begin(115200, SERIAL_8N1, PIN_PI_RX, PIN_PI_TX);

  ready &= ledcSetClockSource(LEDC_USE_APB_CLK);            // C52: ต้องมาก่อน ledcAttach ตัวแรก
  for (int p : {PIN_ML_IN1, PIN_ML_IN2, PIN_MR_IN1, PIN_MR_IN2, PIN_BLOWER}) ready &= ledcAttach(p, MOTOR_HZ, MOTOR_BITS);
  ready &= ledcAttach(PIN_BRUSH, BRUSH_HZ, BRUSH_BITS);

  analogSetPinAttenuation(PIN_VBAT, ADC_11db);
  analogSetPinAttenuation(PIN_SENSE, ADC_11db);
  Wire.begin(PIN_SDA, PIN_SCL, 100000);
  Wire.setTimeOut(5);
  Wire.beginTransmission(PCF_ADDR); Wire.write(0xFF); Wire.endTransmission();   // ตั้งทุกขาเป็นขาเข้า

  const int ep[3] = {PIN_ECHO_L, PIN_ECHO_R, PIN_ECHO_REAR};
  for (int i = 0; i < 3; ++i) {
    echo[i].pin = ep[i]; pinMode(ep[i], INPUT);
    attachInterruptArg(ep[i], onEcho, &echo[i], CHANGE);
  }
  ready &= wdtSetup();                                      // ลูปค้าง 1 s → รีบูต → ขามอเตอร์ดับ
  char b[64];
  snprintf(b, sizeof b, "HI,ARIA_R7_V2,%d,%s,%d", FW_PROTO, wdtResetReason(), ready);
  sendPi(b); Serial.println(b);
}

void loop() {
  wdtFeed();
  const uint32_t now = millis();
  in.estopOk = digitalRead(PIN_ESTOP) == HIGH;
  in.piDone = digitalRead(PIN_PI_DONE) == HIGH;
  linkRead(now);
  tapeRead(now);
  analogIn(now);
  sonar(now);
  if (!ready) in.arm = false;                               // ตั้งค่าขาไม่ครบ ห้ามปลดล็อก
  out = core.step(in, now);
  in.arm = in.disarm = in.ackTape = false;
  apply(out, now);
  report(now);
  delay(1);
}
