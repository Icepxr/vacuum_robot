// Standalone single-servo Y-axis controller for ESP32-S3.
// The ESP32 hosts its own Wi-Fi access point and web UI; no Raspberry Pi is used.

#include <Arduino.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>
#include <esp_idf_version.h>

#include "config.h"
#include "web_ui.h"

#if ESP_IDF_VERSION_MAJOR < 5
#error "servo_web_test requires Arduino-ESP32 core 3.x (ESP-IDF v5)"
#endif

static WebServer webServer(WEB_SERVER_PORT);
static Preferences preferences;
static bool nvsReady = false;
static bool servoAttached = false;
static bool calibrationMode = false;
static bool jogUsesRawPulse = false;
static int servoUsAtBottom = SERVO_US_AT_BOTTOM;
static int servoUsAtTop = SERVO_US_AT_TOP;
static int currentUs = 1500;
static int targetUs = 1500;
static int jogDirection = 0;
static bool webMotionActive = false;
static uint32_t lastServoUpdateMs = 0;
static uint32_t lastWebCommandMs = 0;

static int pulseMinimum() {
  return min(servoUsAtBottom, servoUsAtTop);
}

static int pulseMaximum() {
  return max(servoUsAtBottom, servoUsAtTop);
}

static int percentToUs(int percent) {
  percent = constrain(percent, 0, 100);
  return servoUsAtBottom +
         static_cast<int>((static_cast<long>(servoUsAtTop - servoUsAtBottom) * percent) / 100L);
}

static int usToPercent(int pulseUs) {
  const long span = servoUsAtTop - servoUsAtBottom;
  const long offset = static_cast<long>(pulseUs - servoUsAtBottom) * 100L;
  return constrain(static_cast<int>(offset / span), 0, 100);
}

static int usToDuty(int pulseUs) {
  constexpr uint32_t periodUs = 1000000UL / SERVO_PWM_HZ;
  return static_cast<int>((static_cast<uint32_t>(pulseUs) * SERVO_PWM_MAX + periodUs / 2) /
                          periodUs);
}

static bool isMoving() {
  return servoAttached && (jogDirection != 0 || currentUs != targetUs);
}

static bool attachServoAtStart() {
  if (servoAttached) return true;
  currentUs = percentToUs(SERVO_START_PERCENT);
  targetUs = currentUs;
  jogDirection = 0;
  jogUsesRawPulse = false;
  webMotionActive = false;
  if (!ledcAttach(PIN_SERVO_Y, SERVO_PWM_HZ, SERVO_PWM_BITS)) {
    Serial.println("[ERR] ไม่สามารถเปิด PWM เซอร์โวได้");
    return false;
  }
  servoAttached = true;
  ledcWrite(PIN_SERVO_Y, usToDuty(currentUs));
  Serial.printf("[SERVO] เปิด PWM ที่ %d %% (%d us)\n", SERVO_START_PERCENT, currentUs);
  return true;
}

static void stopMotion(const char* reason) {
  jogDirection = 0;
  jogUsesRawPulse = false;
  webMotionActive = false;
  targetUs = currentUs;
  Serial.printf("[STOP/HOLD] %s · %d %% (%d us)\n", reason, usToPercent(currentUs), currentUs);
}

static void detachServo(const char* reason) {
  if (servoAttached) {
    ledcDetach(PIN_SERVO_Y);
    pinMode(PIN_SERVO_Y, OUTPUT);
    digitalWrite(PIN_SERVO_Y, LOW);
  }
  servoAttached = false;
  calibrationMode = false;
  jogDirection = 0;
  jogUsesRawPulse = false;
  webMotionActive = false;
  targetUs = currentUs;
  Serial.printf("[PWM OFF] %s — ระวังเสายกตกถ้ากลไกไม่ล็อกตัวเอง\n", reason);
}

static bool parseIntInRange(const String& text, int minimum, int maximum, int* value) {
  if (!text.length()) return false;
  int index = 0;
  if (text[0] == '-' || text[0] == '+') {
    if (text.length() == 1) return false;
    index = 1;
  }
  for (; index < static_cast<int>(text.length()); ++index) {
    if (!isDigit(text[index])) return false;
  }
  const long parsed = text.toInt();
  if (parsed < minimum || parsed > maximum) return false;
  *value = static_cast<int>(parsed);
  return true;
}

static void updateServo() {
  const uint32_t now = millis();
  if (!servoAttached || now - lastServoUpdateMs < SERVO_UPDATE_MS) return;
  lastServoUpdateMs = now;

  if (jogDirection != 0) {
    if (jogUsesRawPulse) {
      targetUs += jogDirection * SERVO_CALIBRATION_SLEW_US_PER_STEP;
      targetUs = constrain(targetUs, SERVO_CALIBRATION_US_MIN, SERVO_CALIBRATION_US_MAX);
    } else {
      targetUs += jogDirection * (servoUsAtTop > servoUsAtBottom ? 1 : -1) *
                  SERVO_SLEW_US_PER_STEP;
      targetUs = constrain(targetUs, pulseMinimum(), pulseMaximum());
    }
  }

  if (currentUs < targetUs)
    currentUs = min(currentUs + SERVO_SLEW_US_PER_STEP, targetUs);
  else if (currentUs > targetUs)
    currentUs = max(currentUs - SERVO_SLEW_US_PER_STEP, targetUs);

  ledcWrite(PIN_SERVO_Y, usToDuty(currentUs));
}

static void sendJsonStatus() {
  // Status polling is also the browser heartbeat while a commanded move is in progress.
  lastWebCommandMs = millis();
  String json;
  json.reserve(180);
  json = "{\"attached\":";
  json += servoAttached ? "true" : "false";
  json += ",\"storageReady\":";
  json += nvsReady ? "true" : "false";
  json += ",\"calibrationMode\":";
  json += calibrationMode ? "true" : "false";
  json += ",\"moving\":";
  json += isMoving() ? "true" : "false";
  json += ",\"direction\":";
  if (jogDirection != 0)
    json += jogDirection;
  else if (currentUs == targetUs)
    json += 0;
  else
    json += (((targetUs - currentUs) * (servoUsAtTop - servoUsAtBottom) > 0) ? 1 : -1);
  json += ",\"currentUs\":";
  json += currentUs;
  json += ",\"targetUs\":";
  json += targetUs;
  json += ",\"currentPercent\":";
  json += usToPercent(currentUs);
  json += ",\"targetPercent\":";
  json += usToPercent(targetUs);
  json += ",\"bottomUs\":";
  json += servoUsAtBottom;
  json += ",\"topUs\":";
  json += servoUsAtTop;
  json += "}";
  webServer.sendHeader("Cache-Control", "no-store");
  webServer.send(200, "application/json; charset=utf-8", json);
}

static void sendError(int status, const char* message) {
  webServer.send(status, "text/plain; charset=utf-8", message);
}

static void handleEnable() {
  int enabled = 0;
  if (!webServer.hasArg("on") || !parseIntInRange(webServer.arg("on"), 0, 1, &enabled)) {
    sendError(400, "ใช้ on=0 หรือ on=1");
    return;
  }
  lastWebCommandMs = millis();
  if (enabled) {
    if (!attachServoAtStart()) {
      sendError(500, "เปิด PWM ไม่สำเร็จ");
      return;
    }
  } else {
    detachServo("สั่งจากเว็บ");
  }
  webServer.send(204);
}

static void handlePosition() {
  int percent = 0;
  if (!servoAttached) {
    sendError(409, "ต้องเปิด PWM ก่อน");
    return;
  }
  if (!webServer.hasArg("pct") || !parseIntInRange(webServer.arg("pct"), 0, 100, &percent)) {
    sendError(400, "pct ต้องอยู่ในช่วง 0-100");
    return;
  }
  jogDirection = 0;
  jogUsesRawPulse = false;
  calibrationMode = false;
  webMotionActive = true;
  targetUs = percentToUs(percent);
  lastWebCommandMs = millis();
  Serial.printf("[TARGET] %d %% (%d us)\n", percent, targetUs);
  webServer.send(204);
}

static void handleJog() {
  int direction = 0;
  if (!servoAttached) {
    sendError(409, "ต้องเปิด PWM ก่อน");
    return;
  }
  if (!webServer.hasArg("dir") || !parseIntInRange(webServer.arg("dir"), -1, 1, &direction)) {
    sendError(400, "dir ต้องเป็น -1, 0 หรือ 1");
    return;
  }
  if (direction == 0) {
    jogDirection = 0;
    jogUsesRawPulse = false;
    webMotionActive = false;
    targetUs = currentUs;
    lastWebCommandMs = millis();
    webServer.send(204);
    return;
  }
  const bool rawPulse = webServer.hasArg("raw") && webServer.arg("raw") == "1";
  if (rawPulse && !calibrationMode) {
    sendError(409, "ต้องเปิดโหมดตั้งระยะก่อน");
    return;
  }
  if (!rawPulse && calibrationMode) {
    sendError(409, "ให้ออกจากโหมดตั้งระยะก่อนควบคุมความสูง");
    return;
  }
  jogDirection = direction;
  jogUsesRawPulse = rawPulse;
  webMotionActive = direction != 0;
  lastWebCommandMs = millis();
  webServer.send(204);
}

static void handleStop() {
  lastWebCommandMs = millis();
  stopMotion("สั่งจากเว็บ");
  webServer.send(204);
}

static bool validCalibrationPair(int bottomUs, int topUs) {
  return bottomUs >= SERVO_CALIBRATION_US_MIN && bottomUs <= SERVO_CALIBRATION_US_MAX &&
         topUs >= SERVO_CALIBRATION_US_MIN && topUs <= SERVO_CALIBRATION_US_MAX &&
         abs(topUs - bottomUs) >= SERVO_MIN_TRAVEL_US;
}

static void loadCalibration() {
  if (!nvsReady) {
    servoUsAtBottom = SERVO_US_AT_BOTTOM;
    servoUsAtTop = SERVO_US_AT_TOP;
    return;
  }
  const uint32_t savedVersion = preferences.getUInt("calVersion", 0);
  int savedBottom = preferences.getInt("bottomUs", SERVO_US_AT_BOTTOM);
  int savedTop = preferences.getInt("topUs", SERVO_US_AT_TOP);
  if (savedVersion < SERVO_CALIBRATION_SCHEMA_VERSION) {
    savedBottom = SERVO_US_AT_BOTTOM;
    savedTop = SERVO_US_AT_TOP;
    preferences.putInt("bottomUs", savedBottom);
    preferences.putInt("topUs", savedTop);
    preferences.putUInt("calVersion", SERVO_CALIBRATION_SCHEMA_VERSION);
    Serial.printf("[CAL MIGRATE] ใช้ขอบเขตที่วัดได้: bottom=%d us · top=%d us\n",
                  savedBottom, savedTop);
  }
  if (validCalibrationPair(savedBottom, savedTop)) {
    servoUsAtBottom = savedBottom;
    servoUsAtTop = savedTop;
  } else {
    servoUsAtBottom = SERVO_US_AT_BOTTOM;
    servoUsAtTop = SERVO_US_AT_TOP;
    Serial.println("[CAL] ค่าที่บันทึกไม่ถูกต้อง — กลับไปใช้ค่าเริ่มต้น");
  }
  Serial.printf("[CAL] bottom=%d us · top=%d us\n", servoUsAtBottom, servoUsAtTop);
}

static void handleCalibrationMode() {
  int enabled = 0;
  if (!servoAttached) {
    sendError(409, "ต้องเปิด PWM ก่อน");
    return;
  }
  if (!webServer.hasArg("on") || !parseIntInRange(webServer.arg("on"), 0, 1, &enabled)) {
    sendError(400, "ใช้ on=0 หรือ on=1");
    return;
  }
  stopMotion("เปลี่ยนโหมดตั้งระยะ");
  calibrationMode = enabled == 1;
  lastWebCommandMs = millis();
  Serial.printf("[CAL] calibration mode %s\n", calibrationMode ? "ON" : "OFF");
  webServer.send(204);
}

static void handleSaveCalibration() {
  if (!servoAttached || !calibrationMode) {
    sendError(409, "ต้องเปิด PWM และโหมดตั้งระยะก่อน");
    return;
  }
  if (!webServer.hasArg("point")) {
    sendError(400, "point ต้องเป็น bottom, top หรือ reset");
    return;
  }
  if (!nvsReady) {
    sendError(500, "หน่วยความจำ NVS ไม่พร้อม จึงยังบันทึกค่าไม่ได้");
    return;
  }

  stopMotion("บันทึกจุดตั้งระยะ");
  const String point = webServer.arg("point");
  if (point == "reset") {
    servoUsAtBottom = SERVO_US_AT_BOTTOM;
    servoUsAtTop = SERVO_US_AT_TOP;
    preferences.putInt("bottomUs", servoUsAtBottom);
    preferences.putInt("topUs", servoUsAtTop);
  } else if (point == "bottom") {
    if (!validCalibrationPair(currentUs, servoUsAtTop)) {
      sendError(400, "จุดต่ำสุดใกล้จุดสูงสุดเกินไป (ต้องห่างอย่างน้อย 50 us)");
      return;
    }
    servoUsAtBottom = currentUs;
    preferences.putInt("bottomUs", servoUsAtBottom);
  } else if (point == "top") {
    if (!validCalibrationPair(servoUsAtBottom, currentUs)) {
      sendError(400, "จุดสูงสุดใกล้จุดต่ำสุดเกินไป (ต้องห่างอย่างน้อย 50 us)");
      return;
    }
    servoUsAtTop = currentUs;
    preferences.putInt("topUs", servoUsAtTop);
  } else {
    sendError(400, "point ต้องเป็น bottom, top หรือ reset");
    return;
  }

  preferences.putUInt("calVersion", SERVO_CALIBRATION_SCHEMA_VERSION);

  Serial.printf("[CAL SAVED] bottom=%d us · top=%d us\n", servoUsAtBottom, servoUsAtTop);
  webServer.send(204);
}

static void startWebServer() {
  WiFi.mode(WIFI_AP);
  const IPAddress address(192, 168, 4, 1);
  const IPAddress subnet(255, 255, 255, 0);
  WiFi.softAPConfig(address, address, subnet);
  if (!WiFi.softAP(WEB_AP_SSID, WEB_AP_PASSWORD, WEB_AP_CHANNEL)) {
    Serial.println("[ERR] เปิด Wi-Fi Access Point ไม่สำเร็จ");
    return;
  }

  webServer.on("/", HTTP_GET, []() {
    webServer.sendHeader("Cache-Control", "no-store");
    webServer.send_P(200, "text/html; charset=utf-8", SERVO_WEB_UI_HTML);
  });
  webServer.on("/api/status", HTTP_GET, sendJsonStatus);
  webServer.on("/api/enable", HTTP_POST, handleEnable);
  webServer.on("/api/position", HTTP_GET, handlePosition);
  webServer.on("/api/jog", HTTP_POST, handleJog);
  webServer.on("/api/stop", HTTP_POST, handleStop);
  webServer.on("/api/calibration", HTTP_POST, handleCalibrationMode);
  webServer.on("/api/calibration/save", HTTP_POST, handleSaveCalibration);
  webServer.onNotFound([]() { sendError(404, "not found"); });
  webServer.begin();

  Serial.printf("[WEB] ต่อ Wi-Fi '%s' แล้วเปิด http://%s\n",
                WEB_AP_SSID, WiFi.softAPIP().toString().c_str());
}

static void printHelp() {
  Serial.println();
  Serial.println("คำสั่ง Serial:");
  Serial.println("  on           เปิด PWM ที่ 50%");
  Serial.println("  off          ปิด PWM/ปล่อยแรง (เสาอาจตก)");
  Serial.println("  pct 0..100   สั่งตำแหน่งความสูง");
  Serial.println("  + / -        ยก/ลดเป้าหมายครั้งละ 2%");
  Serial.println("  stop         หยุดที่ตำแหน่งปัจจุบันและค้างแรง");
  Serial.println("  st           แสดงสถานะ");
  Serial.printf("  ขอบเขตคงที่: ล่างสุด %d us · บนสุด %d us\n",
                servoUsAtBottom, servoUsAtTop);
}

static void handleSerialCommand(String command) {
  command.trim();
  command.toLowerCase();
  if (!command.length()) return;

  if (command == "?" || command == "help") {
    printHelp();
  } else if (command == "on") {
    attachServoAtStart();
  } else if (command == "off") {
    detachServo("สั่งจาก Serial");
  } else if (command == "stop" || command == "s") {
    stopMotion("สั่งจาก Serial");
  } else if (command == "st") {
    Serial.printf("PWM %s · current %d %% (%d us) · target %d %% (%d us)\n",
                  servoAttached ? "ON" : "OFF", usToPercent(currentUs), currentUs,
                  usToPercent(targetUs), targetUs);
  } else if (command == "+" || command == "-") {
    if (!servoAttached) {
      Serial.println("[ERR] พิมพ์ on ก่อน");
      return;
    }
    const int delta = command == "+" ? 2 : -2;
    targetUs = percentToUs(constrain(usToPercent(targetUs) + delta, 0, 100));
    jogDirection = 0;
    jogUsesRawPulse = false;
    webMotionActive = false;
  } else if (command.startsWith("pct ")) {
    int percent = 0;
    if (!servoAttached) {
      Serial.println("[ERR] พิมพ์ on ก่อน");
    } else if (!parseIntInRange(command.substring(4), 0, 100, &percent)) {
      Serial.println("[ERR] ใช้ pct 0..100");
    } else {
      jogDirection = 0;
      jogUsesRawPulse = false;
      webMotionActive = false;
      targetUs = percentToUs(percent);
      Serial.printf("[TARGET] %d %% (%d us)\n", percent, targetUs);
    }
  } else {
    Serial.println("[ERR] ไม่รู้จักคำสั่ง — พิมพ์ ?");
  }
}

void setup() {
  pinMode(PIN_SERVO_Y, OUTPUT);
  digitalWrite(PIN_SERVO_Y, LOW);
  Serial.begin(115200);
  delay(1500);

  nvsReady = preferences.begin(SERVO_NVS_NAMESPACE, false);
  if (!nvsReady) {
    Serial.println("[ERR] เปิดหน่วยความจำ NVS ไม่สำเร็จ — ใช้ค่าเริ่มต้นเฉพาะรอบนี้");
  }
  loadCalibration();
  currentUs = percentToUs(SERVO_START_PERCENT);
  targetUs = currentUs;

  Serial.println();
  Serial.println("=== MRC-001: Single Servo Y-axis Web Test ===");
  Serial.printf("GPIO %d · saved bottom %d us · saved top %d us · start %d %%\n",
                PIN_SERVO_Y, servoUsAtBottom, servoUsAtTop, SERVO_START_PERCENT);
  Serial.println("PWM ยังปิดอยู่ — เซอร์โวจะไม่ขยับจนกว่าจะกดเปิดจากเว็บหรือพิมพ์ on");
  Serial.println("⚠ ใช้ไฟ 5-6 V แยกสำหรับ MG996R และต่อ GND ร่วมกับ ESP32");
  Serial.println("⚠ ห้ามจ่ายเซอร์โวจากขา 5V ของบอร์ด และยึดกลไกกันตกก่อนทดสอบ");
  startWebServer();
  printHelp();
}

void loop() {
  webServer.handleClient();
  updateServo();

  if (servoAttached && webMotionActive && isMoving() &&
      millis() - lastWebCommandMs > WEB_COMMAND_TIMEOUT_MS) {
    stopMotion("ขาด heartbeat จากเว็บ");
  }

  static String serialBuffer;
  while (Serial.available()) {
    const char character = Serial.read();
    if (character == '\n' || character == '\r') {
      if (serialBuffer.length()) {
        handleSerialCommand(serialBuffer);
        serialBuffer = "";
      }
    } else if (serialBuffer.length() < 64) {
      serialBuffer += character;
    } else {
      serialBuffer = "";
      stopMotion("คำสั่ง Serial ยาวเกินไป");
    }
  }
  delay(2);
}
