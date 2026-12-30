#pragma once

#include <cstdint>
#include <esp_idf_version.h>

#if ESP_IDF_VERSION_MAJOR < 5
#error "env main requires Arduino-ESP32 core 3.x (ESP-IDF v5)"
#endif

// Pin map: system_architecture.md section 3.2
constexpr int PIN_MOT_L_IN1 = 4;
constexpr int PIN_MOT_L_IN2 = 5;
constexpr int PIN_MOT_R_IN1 = 6;
constexpr int PIN_MOT_R_IN2 = 7;
constexpr int PIN_ENC_L_A = 11;
constexpr int PIN_ENC_L_B = 12;
constexpr int PIN_ENC_R_A = 13;
constexpr int PIN_ENC_R_B = 14;
constexpr int PIN_BRUSH_PWM = 16;
constexpr int PIN_SUCTION_EN = 21;
constexpr int PIN_SERVO_A = 17;
constexpr int PIN_SERVO_B = 18;

// Final drive hardware: DRV8871 x2
constexpr uint32_t DRIVE_PWM_HZ = 20000;
constexpr uint8_t DRIVE_PWM_BITS = 11;
constexpr int DRIVE_PWM_MAX = (1 << DRIVE_PWM_BITS) - 1;

// Change only after checking the physical wheel direction on the assembled robot.
constexpr int MOT_L_FORWARD_SIGN = 1;
constexpr int MOT_R_FORWARD_SIGN = 1;
static_assert(MOT_L_FORWARD_SIGN == 1 || MOT_L_FORWARD_SIGN == -1,
              "MOT_L_FORWARD_SIGN must be +1 or -1");
static_assert(MOT_R_FORWARD_SIGN == 1 || MOT_R_FORWARD_SIGN == -1,
              "MOT_R_FORWARD_SIGN must be +1 or -1");

// Side brush: 5 V rail, 20 kHz PWM. Below 60% may not start (3 V motor minimum).
constexpr uint32_t BRUSH_PWM_HZ = 20000;
constexpr uint8_t BRUSH_PWM_BITS = 10;
constexpr int BRUSH_PWM_MAX = (1 << BRUSH_PWM_BITS) - 1;
constexpr int BRUSH_DEFAULT_PCT = 60;
constexpr int BRUSH_MAX_PCT = 100;

// Dual mast servos. Both default to the measured travel from the single-servo
// test; each endpoint can be edited and saved independently from the web UI.
constexpr uint32_t SERVO_PWM_HZ = 50;
constexpr uint8_t SERVO_PWM_BITS = 14;
constexpr int SERVO_PWM_MAX = (1 << SERVO_PWM_BITS) - 1;
constexpr int SERVO_A_BOTTOM_US = 2648;
constexpr int SERVO_A_TOP_US = 2204;
constexpr int SERVO_B_BOTTOM_US = 2648;
constexpr int SERVO_B_TOP_US = 2204;
constexpr int SERVO_START_PERCENT = 50;
constexpr int SERVO_LIMIT_US_MIN = 500;
constexpr int SERVO_LIMIT_US_MAX = 3000;
constexpr int SERVO_MIN_TRAVEL_US = 50;
constexpr int SERVO_SLEW_US_PER_STEP = 8;
constexpr uint32_t SERVO_UPDATE_MS = 20;
constexpr uint32_t SERVO_WEB_TIMEOUT_MS = 900;
constexpr char SERVO_NVS_NAMESPACE[] = "mast-servo";
constexpr uint32_t SERVO_NVS_SCHEMA_VERSION = 1;

static_assert(SERVO_A_BOTTOM_US >= SERVO_LIMIT_US_MIN &&
                  SERVO_A_BOTTOM_US <= SERVO_LIMIT_US_MAX &&
                  SERVO_A_TOP_US >= SERVO_LIMIT_US_MIN &&
                  SERVO_A_TOP_US <= SERVO_LIMIT_US_MAX &&
                  abs(SERVO_A_BOTTOM_US - SERVO_A_TOP_US) >= SERVO_MIN_TRAVEL_US,
              "Invalid Servo A default limits");
static_assert(SERVO_B_BOTTOM_US >= SERVO_LIMIT_US_MIN &&
                  SERVO_B_BOTTOM_US <= SERVO_LIMIT_US_MAX &&
                  SERVO_B_TOP_US >= SERVO_LIMIT_US_MIN &&
                  SERVO_B_TOP_US <= SERVO_LIMIT_US_MAX &&
                  abs(SERVO_B_BOTTOM_US - SERVO_B_TOP_US) >= SERVO_MIN_TRAVEL_US,
              "Invalid Servo B default limits");

// ── Optional encoder and automatic safety ─────────────────────
// Set false when the Hall encoder wires are not connected. The firmware will
// neither initialise PCNT nor stop the motors because encoder counts are zero.
constexpr bool ENABLE_ENCODERS = false;
constexpr bool ENABLE_STALL_PROTECTION = false;

// Encoder: 11 PPR x4 decoding x56 gearbox (used only when enabled above).
constexpr int COUNTS_PER_REV = 2464;
constexpr int PCNT_LIMIT = 30000;

// ── Manual-control settings ───────────────────────────────────
constexpr int DRIVE_DEFAULT_PCT = 25;
constexpr uint32_t DRIVE_RAMP_MS = 300;
constexpr uint32_t REVERSE_PAUSE_MS = 200;

// 0 = unlimited/disabled. Set a time in milliseconds to enable each limit.
constexpr uint32_t DRIVE_MAX_ON_MS = 0;
constexpr uint32_t CLEANING_MAX_ON_MS = 0;
constexpr uint32_t COMMAND_DEADMAN_MS = 0;
constexpr uint32_t STALL_CHECK_MS = 500;
constexpr int STALL_COUNT_MIN = 20;

static_assert(!ENABLE_STALL_PROTECTION || ENABLE_ENCODERS,
              "ENABLE_STALL_PROTECTION requires ENABLE_ENCODERS");

// ── Mobile web controller (ESP32 SoftAP) ──────────────────────
constexpr bool ENABLE_WEB_CONTROL = true;
// ชื่อและรหัส Wi-Fi อยู่ใน secrets.h ซึ่งไม่เข้า git (repo เป็นสาธารณะ)
// คัดลอก secrets.example.h เป็น secrets.h แล้วใส่ค่าเอง
#include "secrets.h"
constexpr uint8_t WEB_AP_CHANNEL = 6;
constexpr uint16_t WEB_SERVER_PORT = 80;

// The phone sends joystick keep-alive packets while a finger is down. If the
// link disappears, stop drive motors automatically. Keep this above 400 ms.
constexpr uint32_t WEB_DRIVE_TIMEOUT_MS = 700;
static_assert(sizeof(WEB_AP_PASSWORD) - 1 >= 8,
              "WEB_AP_PASSWORD must contain at least 8 characters");
static_assert(WEB_DRIVE_TIMEOUT_MS >= 400,
              "WEB_DRIVE_TIMEOUT_MS must be at least 400 ms");

// ── Raspberry Pi UART link ────────────────────────────────────
// USB Serial remains available for flashing/debugging. Pi communication uses
// the physical UART0 pins defined in system_architecture.md section 3.7.
constexpr bool ENABLE_PI_LINK = true;
constexpr int PIN_PI_UART_RX = 44;  // ESP RX <- Pi GPIO14/TXD (physical pin 8)
constexpr int PIN_PI_UART_TX = 43;  // ESP TX -> Pi GPIO15/RXD (physical pin 10)
constexpr uint32_t PI_UART_BAUD = 115200;
constexpr uint32_t PI_DRIVE_TIMEOUT_MS = 500;
constexpr uint32_t PI_TELEMETRY_INTERVAL_MS = 500;
constexpr size_t PI_UART_MAX_LINE = 160;
constexpr bool STOP_CLEANING_ON_PI_LINK_LOSS = true;

// ── Local status display ──────────────────────────────────────
// The project pin map currently specifies a round GC9A01 TFT. If the installed
// module is a 128x64 I2C OLED, AUTO detects address 0x3C first and otherwise
// uses the GC9A01 pin map. You can force either driver or set NONE.
enum class DisplayKind : uint8_t { NONE, AUTO, GC9A01_TFT, SSD1306_OLED };
constexpr DisplayKind DISPLAY_KIND = DisplayKind::AUTO;

constexpr int PIN_TFT_SCK = 38;
constexpr int PIN_TFT_MOSI = 39;
constexpr int PIN_TFT_DC = 40;
constexpr int PIN_TFT_CS = 47;
constexpr int PIN_TFT_RST = -1;  // RST is tied to ESP32 EN in the current wiring

constexpr int PIN_OLED_SDA = 8;
constexpr int PIN_OLED_SCL = 9;
constexpr uint8_t OLED_I2C_ADDRESS = 0x3C;
