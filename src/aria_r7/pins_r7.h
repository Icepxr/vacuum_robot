#pragma once
// pins_r7.h — ผังขา ESP32-S3 N16R8 ของ ARIA R7_v2 (แหล่งเดียวของเลขขาใน src/aria_r7)
// ที่มา: ตารางสายไฟ R7_v2 ฉบับ 2 (31 ธ.ค. 2026 · W043–W136) และบอร์ดเซนเซอร์ฉบับ 3 [แบบ] ยังไม่ได้วัดกับของจริง
// ⚠ ห้ามใช้ src/pins.h กับหุ่นคันนี้ และห้ามแฟลช src/robot ลงคันนี้: คันแรกใช้ 38/39/40/47 เป็นขาจอ
//   ซึ่งคันนี้เป็นปุ่มฉุกเฉิน (39) สัญญาณ Pi ปิดเสร็จ (40) และขาค้างไฟ (47)
#include <stddef.h>
#include <stdint.h>

namespace r7 {

// มอเตอร์ล้อ (DRV8871 ตัวละ 2 ขา)
constexpr int PIN_ML_IN1 = 4,  PIN_ML_IN2 = 5;
constexpr int PIN_MR_IN1 = 6,  PIN_MR_IN2 = 7;
// encoder
constexpr int PIN_EL_A = 11, PIN_EL_B = 12;
constexpr int PIN_ER_A = 13, PIN_ER_B = 14;
// มอเตอร์ดูด แปรง เซอร์โว
constexpr int PIN_BLOWER = 21, PIN_BRUSH = 16;
constexpr int PIN_SERVO_LIFT = 17, PIN_SERVO_TILT = 18;
// HC-SR04 3 ตัว ใช้ TRIG ร่วมกัน
constexpr int PIN_TRIG = 15, PIN_ECHO_L = 41, PIN_ECHO_R = 42, PIN_ECHO_REAR = 1;
// I2C: PCF8574P 0x20 (เซนเซอร์เทป) และ BMI160
constexpr int PIN_SDA = 8, PIN_SCL = 9;
// ไฟและความปลอดภัย
constexpr int PIN_VBAT = 10;      // ADC1 · แบต ÷ 6.0
constexpr int PIN_SENSE = 2;      // ADC1 · สวิตช์ใต้จอ
constexpr int PIN_HOLD = 47;      // HIGH = ค้างไฟทั้งคัน
constexpr int PIN_ESTOP = 39;     // ≈3.0 V ปกติ · 0 = กดปุ่มหรือสายขาด
constexpr int PIN_PI_DONE = 40;   // Pi GPIO26
// UART ไป Pi 5
constexpr int PIN_PI_RX = 44, PIN_PI_TX = 43;

// PCF8574P: บิตของเซนเซอร์เทปแต่ละมุม
constexpr uint8_t PCF_ADDR = 0x20;
constexpr int PCF_BIT_FR = 7, PCF_BIT_FL = 6, PCF_BIT_RR = 5, PCF_BIT_RL = 4;

// ── ตรวจตอนคอมไพล์ ──────────────────────────────
constexpr int ALL_PINS[] = {
  PIN_ML_IN1, PIN_ML_IN2, PIN_MR_IN1, PIN_MR_IN2, PIN_EL_A, PIN_EL_B, PIN_ER_A, PIN_ER_B,
  PIN_BLOWER, PIN_BRUSH, PIN_SERVO_LIFT, PIN_SERVO_TILT, PIN_TRIG, PIN_ECHO_L, PIN_ECHO_R, PIN_ECHO_REAR,
  PIN_SDA, PIN_SCL, PIN_VBAT, PIN_SENSE, PIN_HOLD, PIN_ESTOP, PIN_PI_DONE, PIN_PI_RX, PIN_PI_TX};
constexpr size_t N_PINS = sizeof(ALL_PINS) / sizeof(ALL_PINS[0]);

// 0/3/45/46 strapping · 19/20 USB ที่ใช้แฟลช · 22–25 ไม่มีในชิป · 26–32 flash · 33–37 octal PSRAM · 48 อาจเป็น LED บนบอร์ด
constexpr bool pinForbidden(int p) {
  return p < 0 || p > 48 || p == 0 || p == 3 || p == 45 || p == 46 || p == 19 || p == 20 ||
         (p >= 22 && p <= 37) || p == 48;
}
constexpr bool pinsValid() {
  for (size_t i = 0; i < N_PINS; ++i) {
    if (pinForbidden(ALL_PINS[i])) return false;
    for (size_t j = i + 1; j < N_PINS; ++j)
      if (ALL_PINS[i] == ALL_PINS[j]) return false;
  }
  return true;
}
static_assert(pinsValid(), "ผังขา R7_v2: มีขาซ้ำ หรือใช้ขาต้องห้ามของ ESP32-S3 N16R8");
static_assert(PIN_VBAT >= 1 && PIN_VBAT <= 10 && PIN_SENSE >= 1 && PIN_SENSE <= 10, "ขาวัดแรงดันต้องเป็น ADC1 (GPIO1–10)");

}  // namespace r7
