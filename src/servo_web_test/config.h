#pragma once

#include <Arduino.h>

// ── Hardware ─────────────────────────────────────────────────
constexpr int PIN_SERVO_Y = 17;
constexpr uint32_t SERVO_PWM_HZ = 50;
constexpr uint8_t SERVO_PWM_BITS = 14;
constexpr int SERVO_PWM_MAX = (1 << SERVO_PWM_BITS) - 1;

// Calibrate these two values with the real mechanism before using the full travel.
// Keeping them at 1000-2000 us is intentionally conservative for an MG996R.
// Swap the two values if the physical up/down direction is reversed.
constexpr int SERVO_US_AT_BOTTOM = 2648;
constexpr int SERVO_US_AT_TOP = 2204;
constexpr int SERVO_START_PERCENT = 50;

// Calibration mode may jog farther than the saved normal travel. Approach both
// ends slowly and stop immediately if the servo buzzes, stalls, or draws high current.
constexpr int SERVO_CALIBRATION_US_MIN = 500;
constexpr int SERVO_CALIBRATION_US_MAX = 3000;
constexpr int SERVO_MIN_TRAVEL_US = 50;
constexpr char SERVO_NVS_NAMESPACE[] = "lift-servo";
// Increment only for an intentional one-time calibration migration.
// Version 2 adopts both measured endpoints: bottom 2648 us and top 2204 us.
constexpr uint32_t SERVO_CALIBRATION_SCHEMA_VERSION = 2;

// Non-blocking ramp: 8 us every 20 ms = 400 us/s.
constexpr int SERVO_SLEW_US_PER_STEP = 8;
constexpr int SERVO_CALIBRATION_SLEW_US_PER_STEP = 2;
constexpr uint32_t SERVO_UPDATE_MS = 20;

// A held web button must renew its command. A lost page stops travel and keeps torque.
constexpr uint32_t WEB_COMMAND_TIMEOUT_MS = 900;

// ESP32 creates this access point; no router or Raspberry Pi is required.
// ชื่อและรหัส Wi-Fi อยู่ใน secrets.h ซึ่งไม่เข้า git (repo เป็นสาธารณะ)
// คัดลอก secrets.example.h เป็น secrets.h แล้วใส่ค่าเอง
#include "secrets.h"
constexpr uint8_t WEB_AP_CHANNEL = 6;
constexpr uint16_t WEB_SERVER_PORT = 80;

static_assert(SERVO_US_AT_BOTTOM >= SERVO_CALIBRATION_US_MIN &&
                  SERVO_US_AT_BOTTOM <= SERVO_CALIBRATION_US_MAX,
              "SERVO_US_AT_BOTTOM is outside the calibration range");
static_assert(SERVO_US_AT_TOP >= SERVO_CALIBRATION_US_MIN &&
                  SERVO_US_AT_TOP <= SERVO_CALIBRATION_US_MAX,
              "SERVO_US_AT_TOP is outside the calibration range");
static_assert(SERVO_US_AT_BOTTOM != SERVO_US_AT_TOP,
              "Bottom and top pulse widths must differ");
static_assert(SERVO_CALIBRATION_US_MIN < SERVO_CALIBRATION_US_MAX,
              "Invalid calibration pulse range");
static_assert(SERVO_START_PERCENT >= 0 && SERVO_START_PERCENT <= 100,
              "SERVO_START_PERCENT must be 0-100");
static_assert(sizeof(WEB_AP_PASSWORD) - 1 >= 8,
              "WEB_AP_PASSWORD must contain at least 8 characters");
