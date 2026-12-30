// MRC-001 integrated actuator console
// Controls drive motors, blower, side brush and two mast servos from Serial/web.
// Type ? at 115200 baud for Serial commands.

#include <Arduino.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>

#include "config.h"
#include "encoder.h"
#include "mast_servo.h"
#include "motor.h"
#include "pi_link.h"
#include "robot_display.h"
#include "web_ui.h"

static DriveMotor motorL;
static DriveMotor motorR;
static DriveEncoder encoderL;
static DriveEncoder encoderR;
static MastServo servoA;
static MastServo servoB;
static Preferences servoPreferences;
static bool servoPreferencesReady = false;
static bool encodersReady = false;
static WebServer webServer(WEB_SERVER_PORT);
static bool webReady = false;
static PiLink piLink;
static RobotDisplay robotDisplay;
static bool displayReady = false;
static bool piDriveActive = false;
static bool piCleaningActive = false;
static uint32_t lastPiDriveMs = 0;
static uint32_t lastPiTelemetryMs = 0;
static String piNetworkStatus = "CONNECTING";
static String piNetworkLabel = "Raspberry Pi";
static String piIpAddress = "-";
static uint16_t piWebPort = 0;
static int piWifiRssi = 0;

static bool driveActive = false;
static bool webDriveActive = false;
static bool suctionOn = false;
static bool goMode = false;
static int brushPercent = 0;
static int driveLeftPercent = 0;
static int driveRightPercent = 0;
static uint32_t driveStartedMs = 0;
static uint32_t lastWebDriveMs = 0;
static uint32_t suctionStartedMs = 0;
static uint32_t brushStartedMs = 0;
static uint32_t lastCommandMs = 0;
static uint32_t lastStallCheckMs = 0;
static int64_t lastStallCountL = 0;
static int64_t lastStallCountR = 0;

static bool validServoLimits(int bottomUs, int topUs) {
  return bottomUs >= SERVO_LIMIT_US_MIN && bottomUs <= SERVO_LIMIT_US_MAX &&
         topUs >= SERVO_LIMIT_US_MIN && topUs <= SERVO_LIMIT_US_MAX &&
         abs(bottomUs - topUs) >= SERVO_MIN_TRAVEL_US;
}

static void loadServoLimits() {
  int aBottom = SERVO_A_BOTTOM_US;
  int aTop = SERVO_A_TOP_US;
  int bBottom = SERVO_B_BOTTOM_US;
  int bTop = SERVO_B_TOP_US;
  servoPreferencesReady = servoPreferences.begin(SERVO_NVS_NAMESPACE, false);
  if (servoPreferencesReady &&
      servoPreferences.getUInt("schema", 0) == SERVO_NVS_SCHEMA_VERSION) {
    aBottom = servoPreferences.getInt("aBottom", aBottom);
    aTop = servoPreferences.getInt("aTop", aTop);
    bBottom = servoPreferences.getInt("bBottom", bBottom);
    bTop = servoPreferences.getInt("bTop", bTop);
  }
  if (!validServoLimits(aBottom, aTop)) {
    aBottom = SERVO_A_BOTTOM_US;
    aTop = SERVO_A_TOP_US;
  }
  if (!validServoLimits(bBottom, bTop)) {
    bBottom = SERVO_B_BOTTOM_US;
    bTop = SERVO_B_TOP_US;
  }
  servoA.begin(PIN_SERVO_A, aBottom, aTop);
  servoB.begin(PIN_SERVO_B, bBottom, bTop);
  Serial.printf("[SERVO LIMITS] A bottom/top %d/%d us · B bottom/top %d/%d us\n",
                aBottom, aTop, bBottom, bTop);
}

static bool elapsed(uint32_t since, uint32_t duration) {
  return millis() - since >= duration;
}

static bool parseIntInRange(String text, int minimum, int maximum, int* value) {
  text.trim();
  if (!text.length()) return false;
  int index = 0;
  if (text[0] == '+' || text[0] == '-') {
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

static int splitTokens(const String& input, String* tokens, int capacity) {
  int count = 0;
  int index = 0;
  while (index < static_cast<int>(input.length())) {
    while (index < static_cast<int>(input.length()) && input[index] == ' ') ++index;
    if (index >= static_cast<int>(input.length())) break;
    if (count >= capacity) return capacity + 1;
    const int start = index;
    while (index < static_cast<int>(input.length()) && input[index] != ' ') ++index;
    tokens[count++] = input.substring(start, index);
  }
  return count;
}

static void setMotorPinsLow() {
  const int pins[] = {PIN_MOT_L_IN1, PIN_MOT_L_IN2, PIN_MOT_R_IN1, PIN_MOT_R_IN2,
                      PIN_BRUSH_PWM, PIN_SUCTION_EN, PIN_SERVO_A, PIN_SERVO_B};
  for (int pin : pins) {
    pinMode(pin, OUTPUT);
    digitalWrite(pin, LOW);
  }
}

static void brakeDrive() {
  motorL.brake();
  motorR.brake();
  driveActive = false;
  webDriveActive = false;
  piDriveActive = false;
  goMode = false;
  driveLeftPercent = 0;
  driveRightPercent = 0;
}

static void stopDrive(const char* reason) {
  brakeDrive();
  Serial.printf("[DRIVE STOP] %s\n", reason);
}

static void setSuction(bool enable) {
  if (enable && !suctionOn) suctionStartedMs = millis();
  digitalWrite(PIN_SUCTION_EN, enable ? HIGH : LOW);
  suctionOn = enable;
  Serial.printf("[SUCTION] %s\n", enable ? "ON" : "OFF");
}

static void setBrush(int percent) {
  percent = constrain(percent, 0, BRUSH_MAX_PCT);
  if (percent > 0 && brushPercent == 0) brushStartedMs = millis();
  brushPercent = percent;
  ledcWrite(PIN_BRUSH_PWM, (brushPercent * BRUSH_PWM_MAX) / 100);
  Serial.printf("[BRUSH] %d %%\n", brushPercent);
  if (brushPercent > 0 && brushPercent < 60)
    Serial.println("        ค่าต่ำกว่า 60 % อาจไม่ออกตัว เพราะแรงดันเฉลี่ยต่ำกว่า 3 V");
}

static void stopCleaning(const char* reason) {
  setBrush(0);
  setSuction(false);
  Serial.printf("[CLEAN STOP] %s\n", reason);
  piCleaningActive = false;
}

static void stopAll(const char* reason) {
  brakeDrive();
  setBrush(0);
  setSuction(false);
  if (servoA.attached()) servoA.stopHold(reason);
  if (servoB.attached()) servoB.stopHold(reason);
  piCleaningActive = false;
  Serial.printf("[ALL STOP] %s\n", reason);
}

static void rampRawTo(int targetL, int targetR) {
  if (DRIVE_RAMP_MS == 0) {
    motorL.setDuty(targetL);
    motorR.setDuty(targetR);
    return;
  }
  const int startL = motorL.duty();
  const int startR = motorR.duty();
  const uint32_t started = millis();
  while (!elapsed(started, DRIVE_RAMP_MS)) {
    const double ratio = static_cast<double>(millis() - started) / DRIVE_RAMP_MS;
    motorL.setDuty(startL + static_cast<int>((targetL - startL) * ratio));
    motorR.setDuty(startR + static_cast<int>((targetR - startR) * ratio));
    delay(5);
  }
  motorL.setDuty(targetL);
  motorR.setDuty(targetR);
}

static bool changesDirection(int current, int target) {
  return current != 0 && target != 0 && ((current > 0) != (target > 0));
}

static void safeRampRawTo(int targetL, int targetR) {
  if (changesDirection(motorL.duty(), targetL) ||
      changesDirection(motorR.duty(), targetR)) {
    rampRawTo(0, 0);
    motorL.brake();
    motorR.brake();
    delay(REVERSE_PAUSE_MS);
  }
  rampRawTo(targetL, targetR);
}

// left/right are robot-relative percentages: -100 backward, +100 forward.
static void startDrive(int leftPercent, int rightPercent, bool combinedGo = false) {
  if (leftPercent == 0 && rightPercent == 0) {
    stopDrive("สั่งความเร็ว 0 %");
    return;
  }
  const int dutyL = leftPercent * 10 * MOT_L_FORWARD_SIGN;
  const int dutyR = rightPercent * 10 * MOT_R_FORWARD_SIGN;
  safeRampRawTo(dutyL, dutyR);
  driveActive = true;
  webDriveActive = false;
  piDriveActive = false;
  goMode = combinedGo;
  driveLeftPercent = leftPercent;
  driveRightPercent = rightPercent;
  driveStartedMs = millis();
  if (ENABLE_STALL_PROTECTION && encodersReady) {
    lastStallCheckMs = millis();
    lastStallCountL = encoderL.count();
    lastStallCountR = encoderR.count();
  }
  Serial.printf("[DRIVE] L %+d %% · R %+d %% (raw L %+d‰ · R %+d‰)\n",
                leftPercent, rightPercent, dutyL, dutyR);
}

// Joystick updates arrive many times per second. Ramp only when taking control from rest;
// subsequent updates go straight to the requested duty so the phone feels responsive.
// A short zero crossing prevents an instantaneous electrical reversal of either motor.
static void startWebDrive(int leftPercent, int rightPercent) {
  leftPercent = constrain(leftPercent, -100, 100);
  rightPercent = constrain(rightPercent, -100, 100);
  if (leftPercent == 0 && rightPercent == 0) {
    if (driveActive) stopDrive("ปล่อยจอย");
    return;
  }

  const int dutyL = leftPercent * 10 * MOT_L_FORWARD_SIGN;
  const int dutyR = rightPercent * 10 * MOT_R_FORWARD_SIGN;
  if (!driveActive) {
    safeRampRawTo(dutyL, dutyR);
  } else {
    const bool reverseL = changesDirection(motorL.duty(), dutyL);
    const bool reverseR = changesDirection(motorR.duty(), dutyR);
    if (reverseL) motorL.setDuty(0);
    if (reverseR) motorR.setDuty(0);
    if (reverseL || reverseR) delay(30);
    motorL.setDuty(dutyL);
    motorR.setDuty(dutyR);
  }

  driveActive = true;
  webDriveActive = true;
  piDriveActive = false;
  goMode = false;
  driveLeftPercent = leftPercent;
  driveRightPercent = rightPercent;
  driveStartedMs = millis();  // a live joystick packet renews the manual drive session
  lastWebDriveMs = millis();
  lastCommandMs = millis();
}

static void startPiDrive(int leftPercent, int rightPercent) {
  startWebDrive(leftPercent, rightPercent);
  webDriveActive = false;
  piDriveActive = driveActive;
  lastPiDriveMs = millis();
}

static void refreshDisplay() {
  if (!displayReady) return;
  robotDisplay.showNetwork(piNetworkStatus, piNetworkLabel, piIpAddress,
                           piWebPort, piWifiRssi, piLink.connected());
}

static void handlePiPacket(const PiPacket& packet) {
  lastCommandMs = millis();
  switch (packet.type) {
    case PiPacketType::HEARTBEAT:
      piLink.sendAck(packet.sequence, "OK");
      break;
    case PiPacketType::NETWORK:
      piNetworkStatus = packet.networkStatus;
      piIpAddress = packet.ipAddress;
      piWebPort = packet.webPort;
      piWifiRssi = packet.rssi;
      piNetworkLabel = packet.networkLabel;
      refreshDisplay();
      piLink.sendAck(packet.sequence, "OK");
      break;
    case PiPacketType::DRIVE:
      startPiDrive(packet.leftPercent, packet.rightPercent);
      piLink.sendAck(packet.sequence, "OK");
      break;
    case PiPacketType::CLEANING:
      setSuction(packet.suction);
      setBrush(packet.brushPercent);
      piCleaningActive = packet.suction || packet.brushPercent > 0;
      piLink.sendAck(packet.sequence, "OK");
      break;
    case PiPacketType::STOP_ALL:
      stopAll("Pi/Web emergency stop");
      piLink.sendAck(packet.sequence, "OK");
      break;
    default:
      piLink.sendAck(packet.sequence, "INVALID");
      break;
  }
}

static void startCleaning() {
  setSuction(true);
  setBrush(BRUSH_DEFAULT_PCT);
}

static void appendServoStatus(String& json, const char* key, const MastServo& servo) {
  json += ",\"";
  json += key;
  json += "\":{\"attached\":";
  json += servo.attached() ? "true" : "false";
  json += ",\"moving\":";
  json += servo.moving() ? "true" : "false";
  json += ",\"direction\":";
  json += servo.direction();
  json += ",\"currentUs\":";
  json += servo.currentUs();
  json += ",\"targetUs\":";
  json += servo.targetUs();
  json += ",\"currentPercent\":";
  json += servo.currentPercent();
  json += ",\"targetPercent\":";
  json += servo.targetPercent();
  json += ",\"bottomUs\":";
  json += servo.bottomUs();
  json += ",\"topUs\":";
  json += servo.topUs();
  json += '}';
}

static void sendJsonStatus() {
  const uint32_t now = millis();
  servoA.refreshWebHeartbeat(now);
  servoB.refreshWebHeartbeat(now);
  String json;
  json.reserve(520);
  json = "{\"drive\":";
  json += driveActive ? "true" : "false";
  json += ",\"left\":";
  json += driveLeftPercent;
  json += ",\"right\":";
  json += driveRightPercent;
  json += ",\"suction\":";
  json += suctionOn ? "true" : "false";
  json += ",\"brush\":";
  json += brushPercent;
  json += ",\"encoder\":";
  json += encodersReady ? "true" : "false";
  appendServoStatus(json, "servoA", servoA);
  appendServoStatus(json, "servoB", servoB);
  json += ",\"storageReady\":";
  json += servoPreferencesReady ? "true" : "false";
  json += "}";
  webServer.sendHeader("Cache-Control", "no-store");
  webServer.send(200, "application/json; charset=utf-8", json);
}

static void sendWebError(const char* message) {
  webServer.send(400, "text/plain; charset=utf-8", message);
}

static void handleWebDrive() {
  int left = 0;
  int right = 0;
  if (!webServer.hasArg("l") || !webServer.hasArg("r") ||
      !parseIntInRange(webServer.arg("l"), -100, 100, &left) ||
      !parseIntInRange(webServer.arg("r"), -100, 100, &right)) {
    sendWebError("ใช้ l และ r ช่วง -100..100");
    return;
  }
  startWebDrive(left, right);
  webServer.send(204);
}

static void handleWebSuction() {
  int on = 0;
  if (!webServer.hasArg("on") || !parseIntInRange(webServer.arg("on"), 0, 1, &on)) {
    sendWebError("ใช้ on=0 หรือ on=1");
    return;
  }
  lastCommandMs = millis();
  piCleaningActive = false;
  setSuction(on == 1);
  sendJsonStatus();
}

static void handleWebBrush() {
  int percent = 0;
  if (!webServer.hasArg("pct") ||
      !parseIntInRange(webServer.arg("pct"), 0, BRUSH_MAX_PCT, &percent)) {
    sendWebError("ใช้ pct ช่วง 0..100");
    return;
  }
  lastCommandMs = millis();
  piCleaningActive = false;
  setBrush(percent);
  sendJsonStatus();
}

static void handleWebClean() {
  int on = 0;
  if (!webServer.hasArg("on") || !parseIntInRange(webServer.arg("on"), 0, 1, &on)) {
    sendWebError("ใช้ on=0 หรือ on=1");
    return;
  }
  lastCommandMs = millis();
  piCleaningActive = false;
  if (on == 1) startCleaning();
  else stopCleaning("ปิดจากเว็บ");
  sendJsonStatus();
}

static MastServo* requestedServo() {
  if (!webServer.hasArg("id")) return nullptr;
  if (webServer.arg("id") == "a") return &servoA;
  if (webServer.arg("id") == "b") return &servoB;
  return nullptr;
}

static void handleWebServoEnable() {
  MastServo* servo = requestedServo();
  const bool both = webServer.hasArg("id") && webServer.arg("id") == "both";
  int on = 0;
  if ((!servo && !both) || !webServer.hasArg("on") ||
      !parseIntInRange(webServer.arg("on"), 0, 1, &on)) {
    sendWebError("ใช้ id=a|b|both และ on=0|1");
    return;
  }
  lastCommandMs = millis();
  if (both) {
    if (on == 1) {
      const bool readyA = servoA.attachAtMiddle();
      const bool readyB = servoB.attachAtMiddle();
      if (!readyA || !readyB) {
        servoA.detach("เปิด Servo A+B ไม่สำเร็จ");
        servoB.detach("เปิด Servo A+B ไม่สำเร็จ");
        webServer.send(500, "text/plain; charset=utf-8", "เปิด PWM servo A+B ไม่สำเร็จ");
        return;
      }
    } else {
      servoA.detach("ปิด A+B จากเว็บ");
      servoB.detach("ปิด A+B จากเว็บ");
    }
    sendJsonStatus();
    return;
  }
  if (on == 1) {
    if (!servo->attachAtMiddle()) {
      webServer.send(500, "text/plain; charset=utf-8", "เปิด PWM servo ไม่สำเร็จ");
      return;
    }
  } else {
    servo->detach("ปิดจากเว็บ");
  }
  sendJsonStatus();
}

static void handleWebServoJog() {
  MastServo* servo = requestedServo();
  const bool both = webServer.hasArg("id") && webServer.arg("id") == "both";
  int direction = 0;
  if ((!servo && !both) || !webServer.hasArg("dir") ||
      !parseIntInRange(webServer.arg("dir"), -1, 1, &direction)) {
    sendWebError("ใช้ id=a|b|both และ dir=-1|0|1");
    return;
  }
  if (both) {
    if (!servoA.attached() || !servoB.attached()) {
      webServer.send(409, "text/plain; charset=utf-8", "ต้องเปิด PWM servo A+B ก่อน");
      return;
    }
    servoA.jog(direction);
    servoB.jog(direction);
    lastCommandMs = millis();
    webServer.send(204);
    return;
  }
  if (!servo->jog(direction)) {
    webServer.send(409, "text/plain; charset=utf-8", "ต้องเปิด PWM servo ก่อน");
    return;
  }
  lastCommandMs = millis();
  webServer.send(204);
}

static void handleWebServoPosition() {
  MastServo* servo = requestedServo();
  const bool both = webServer.hasArg("id") && webServer.arg("id") == "both";
  int percent = 0;
  if ((!servo && !both) || !webServer.hasArg("pct") ||
      !parseIntInRange(webServer.arg("pct"), 0, 100, &percent)) {
    sendWebError("ใช้ id=a|b|both และ pct=0..100");
    return;
  }
  if (both) {
    if (!servoA.moveToPercent(percent) || !servoB.moveToPercent(percent)) {
      servoA.stopHold("คำสั่ง A+B ไม่ครบ");
      servoB.stopHold("คำสั่ง A+B ไม่ครบ");
      webServer.send(409, "text/plain; charset=utf-8", "ต้องเปิด PWM servo A+B ก่อน");
      return;
    }
    lastCommandMs = millis();
    webServer.send(204);
    return;
  }
  if (!servo->moveToPercent(percent)) {
    webServer.send(409, "text/plain; charset=utf-8", "ต้องเปิด PWM servo ก่อน");
    return;
  }
  lastCommandMs = millis();
  webServer.send(204);
}

static void handleWebServoLimits() {
  MastServo* servo = requestedServo();
  int bottomUs = 0;
  int topUs = 0;
  if (!servo || !webServer.hasArg("bottom") || !webServer.hasArg("top") ||
      !parseIntInRange(webServer.arg("bottom"), SERVO_LIMIT_US_MIN,
                       SERVO_LIMIT_US_MAX, &bottomUs) ||
      !parseIntInRange(webServer.arg("top"), SERVO_LIMIT_US_MIN,
                       SERVO_LIMIT_US_MAX, &topUs) ||
      !validServoLimits(bottomUs, topUs)) {
    sendWebError("bottom/top ต้องอยู่ 500..3000 us และห่างกันอย่างน้อย 50 us");
    return;
  }
  if (!servoPreferencesReady) {
    webServer.send(500, "text/plain; charset=utf-8", "NVS ไม่พร้อมบันทึกค่า");
    return;
  }
  servo->stopHold("บันทึกขอบเขตใหม่");
  servo->setLimits(bottomUs, topUs);
  const bool isA = servo == &servoA;
  servoPreferences.putInt(isA ? "aBottom" : "bBottom", bottomUs);
  servoPreferences.putInt(isA ? "aTop" : "bTop", topUs);
  servoPreferences.putUInt("schema", SERVO_NVS_SCHEMA_VERSION);
  lastCommandMs = millis();
  Serial.printf("[SERVO %c LIMITS SAVED] bottom=%d us · top=%d us\n",
                isA ? 'A' : 'B', bottomUs, topUs);
  sendJsonStatus();
}

static bool startWebControl() {
  if (!ENABLE_WEB_CONTROL) return true;
  WiFi.mode(WIFI_AP);
  WiFi.setSleep(false);
  if (!WiFi.softAP(WEB_AP_SSID, WEB_AP_PASSWORD, WEB_AP_CHANNEL)) return false;

  webServer.on("/", HTTP_GET, []() {
    webServer.sendHeader("Cache-Control", "no-store");
    webServer.send_P(200, "text/html; charset=utf-8", WEB_UI_HTML);
  });
  webServer.on("/api/status", HTTP_GET, sendJsonStatus);
  webServer.on("/api/drive", HTTP_GET, handleWebDrive);
  webServer.on("/api/suction", HTTP_GET, handleWebSuction);
  webServer.on("/api/brush", HTTP_GET, handleWebBrush);
  webServer.on("/api/clean", HTTP_GET, handleWebClean);
  webServer.on("/api/servo/enable", HTTP_POST, handleWebServoEnable);
  webServer.on("/api/servo/jog", HTTP_POST, handleWebServoJog);
  webServer.on("/api/servo/position", HTTP_POST, handleWebServoPosition);
  webServer.on("/api/servo/limits", HTTP_POST, handleWebServoLimits);
  webServer.on("/api/stop", HTTP_ANY, []() {
    lastCommandMs = millis();
    stopAll("หยุดฉุกเฉินจากเว็บ");
    sendJsonStatus();
  });
  webServer.onNotFound([]() { webServer.send(404, "text/plain", "Not found"); });
  webServer.begin();
  webReady = true;
  return true;
}

static void printStatus() {
  Serial.println();
  Serial.println("=== STATUS ===");
  Serial.printf("drive  : %s · raw L %+d‰ · R %+d‰ · PWM %u Hz\n",
                driveActive ? "ON" : "OFF", motorL.duty(), motorR.duty(),
                (unsigned)DRIVE_PWM_HZ);
  if (encodersReady) {
    const int64_t countL = encoderL.count();
    const int64_t countR = encoderR.count();
    Serial.printf("encoder: L %lld (%.3f rev) · R %lld (%.3f rev)\n",
                  countL, static_cast<double>(countL) / COUNTS_PER_REV,
                  countR, static_cast<double>(countR) / COUNTS_PER_REV);
  } else {
    Serial.println("encoder: DISABLED (ตั้งค่าใน system_main/config.h)");
  }
  Serial.printf("suction: %s (GPIO on/off only)\n", suctionOn ? "ON" : "OFF");
  Serial.printf("brush  : %d %% · PWM %u Hz\n", brushPercent, (unsigned)BRUSH_PWM_HZ);
  Serial.printf("servo A: PWM %s · %d %% (%d us) · limits %d/%d us\n",
                servoA.attached() ? "ON" : "OFF", servoA.currentPercent(),
                servoA.currentUs(), servoA.bottomUs(), servoA.topUs());
  Serial.printf("servo B: PWM %s · %d %% (%d us) · limits %d/%d us\n",
                servoB.attached() ? "ON" : "OFF", servoB.currentPercent(),
                servoB.currentUs(), servoB.bottomUs(), servoB.topUs());
  if (webReady) {
    Serial.printf("web    : Wi-Fi %s · http://%s\n", WEB_AP_SSID,
                  WiFi.softAPIP().toString().c_str());
  } else {
    Serial.println("web    : OFF");
  }
  Serial.printf("pi link: %s · %s:%u · Wi-Fi %d dBm\n",
                piLink.connected() ? "CONNECTED" : "DISCONNECTED",
                piIpAddress.c_str(), piWebPort, piWifiRssi);
}

static void printHelp() {
  Serial.println();
  Serial.println("┌─ env main: ควบคุมทั้งระบบ ─────────────────────────────┐");
  Serial.println("│ forward/fw [0-100]       เดินหน้า (ค่าเริ่มต้น 25 %)   │");
  Serial.println("│ backward/bw [0-100]      ถอยหลัง (ค่าเริ่มต้น 25 %)   │");
  Serial.println("│ left/right [0-100]       หมุนอยู่กับที่                │");
  Serial.println("│ drive <L> <R>            สั่งล้อแยก -100..100 %       │");
  Serial.println("│ ds                       หยุดเฉพาะมอเตอร์ขับ           │");
  Serial.println("│ suction on/off           เปิด/ปิด blower               │");
  Serial.println("│ blower on/off            ชื่อเรียกแทน suction          │");
  Serial.println("│ brush <0-100>/off        ตั้งกำลังแปรง                 │");
  Serial.println("│ clean on/off             เปิด/ปิด blower + แปรง 60 %  │");
  Serial.println("│ servo A/B ควบคุมแยกและตั้งขอบเขตจากหน้าเว็บ           │");
  Serial.println("│ go forward [0-100]       ดูด+กวาด+เดินหน้า             │");
  Serial.println("│ go backward [0-100]      ดูด+กวาด+ถอยหลัง             │");
  Serial.println("│ stop/off/s               หยุดทุกระบบทันที              │");
  Serial.println("│ st                       แสดงสถานะทั้งหมด              │");
  Serial.println("│ z                        รีเซ็ต encoder counts          │");
  Serial.println("│ ?                        แสดงคำสั่ง                    │");
  Serial.println("└────────────────────────────────────────────────────────┘");
  Serial.printf("encoder %s · stall protection %s\n",
                ENABLE_ENCODERS ? "ON" : "OFF",
                ENABLE_STALL_PROTECTION ? "ON" : "OFF");
  Serial.printf("time limits: drive %s · cleaning %s · deadman %s\n",
                DRIVE_MAX_ON_MS == 0 ? "ไม่จำกัด" : "ON",
                CLEANING_MAX_ON_MS == 0 ? "ไม่จำกัด" : "ON",
                COMMAND_DEADMAN_MS == 0 ? "ไม่จำกัด" : "ON");
  Serial.printf("ทิศ forward: L sign %+d · R sign %+d (แก้ได้ใน system_main/config.h)\n",
                MOT_L_FORWARD_SIGN, MOT_R_FORWARD_SIGN);
  if (webReady)
    Serial.printf("เว็บมือถือ: ต่อ Wi-Fi %s แล้วเปิด http://%s\n",
                  WEB_AP_SSID, WiFi.softAPIP().toString().c_str());
  Serial.println("เว็บหลักบน Pi: ดู IP/port จากจอเมื่อ Pi เชื่อม Wi-Fi แล้ว");
}

static bool parseOptionalPercent(String* tokens, int tokenCount, int* percent) {
  if (tokenCount == 1) {
    *percent = DRIVE_DEFAULT_PCT;
    return true;
  }
  return tokenCount == 2 && parseIntInRange(tokens[1], 0, 100, percent);
}

static void handleCommand(String command) {
  command.trim();
  command.toLowerCase();
  if (!command.length()) return;
  lastCommandMs = millis();

  String tokens[4];
  const int tokenCount = splitTokens(command, tokens, 4);
  if (tokenCount < 1 || tokenCount > 4) {
    Serial.println("[ERR] คำสั่งยาวเกินไป — พิมพ์ ? เพื่อดูรูปแบบ");
    return;
  }

  const String& verb = tokens[0];
  if ((verb == "?" || verb == "h" || verb == "help") && tokenCount == 1) {
    printHelp();
    return;
  }
  if ((verb == "s" || verb == "stop" || verb == "off") && tokenCount == 1) {
    stopAll("ผู้ใช้สั่งหยุด");
    return;
  }
  if (verb == "ds" && tokenCount == 1) {
    stopDrive("ผู้ใช้สั่งหยุดเฉพาะชุดขับ");
    return;
  }
  if (verb == "st" && tokenCount == 1) {
    printStatus();
    return;
  }
  if (verb == "z" && tokenCount == 1) {
    if (!encodersReady) {
      Serial.println("[ERR] encoder ถูกปิดไว้ใน system_main/config.h");
      return;
    }
    encoderL.zero();
    encoderR.zero();
    Serial.println("[OK] รีเซ็ต encoder counts แล้ว");
    return;
  }

  if (verb == "forward" || verb == "fw" || verb == "backward" || verb == "bw" ||
      verb == "left" || verb == "right") {
    int percent = DRIVE_DEFAULT_PCT;
    if (!parseOptionalPercent(tokens, tokenCount, &percent)) {
      Serial.println("[ERR] ใช้: forward|backward|left|right [0-100]");
      return;
    }
    if (verb == "forward" || verb == "fw") startDrive(percent, percent);
    else if (verb == "backward" || verb == "bw") startDrive(-percent, -percent);
    else if (verb == "left") startDrive(-percent, percent);
    else startDrive(percent, -percent);
    return;
  }

  if (verb == "drive") {
    int left = 0;
    int right = 0;
    if (tokenCount != 3 || !parseIntInRange(tokens[1], -100, 100, &left) ||
        !parseIntInRange(tokens[2], -100, 100, &right)) {
      Serial.println("[ERR] ใช้: drive <ซ้าย -100..100> <ขวา -100..100>");
      return;
    }
    startDrive(left, right);
    return;
  }

  if (verb == "suction" || verb == "blower") {
    if (tokenCount != 2 || (tokens[1] != "on" && tokens[1] != "off")) {
      Serial.println("[ERR] ใช้: suction on|off");
      return;
    }
    piCleaningActive = false;
    setSuction(tokens[1] == "on");
    return;
  }

  if (verb == "brush") {
    int percent = 0;
    if (tokenCount != 2 ||
        (tokens[1] != "off" && !parseIntInRange(tokens[1], 0, BRUSH_MAX_PCT, &percent))) {
      Serial.println("[ERR] ใช้: brush <0-100> หรือ brush off");
      return;
    }
    piCleaningActive = false;
    setBrush(tokens[1] == "off" ? 0 : percent);
    return;
  }

  if (verb == "clean") {
    if (tokenCount != 2 || (tokens[1] != "on" && tokens[1] != "off")) {
      Serial.println("[ERR] ใช้: clean on|off");
      return;
    }
    piCleaningActive = false;
    if (tokens[1] == "on") startCleaning();
    else stopCleaning("ผู้ใช้สั่งปิดชุดทำความสะอาด");
    return;
  }

  if (verb == "go") {
    int percent = DRIVE_DEFAULT_PCT;
    if ((tokenCount != 2 && tokenCount != 3) ||
        (tokens[1] != "forward" && tokens[1] != "fw" &&
         tokens[1] != "backward" && tokens[1] != "bw") ||
        (tokenCount == 3 && !parseIntInRange(tokens[2], 0, 100, &percent))) {
      Serial.println("[ERR] ใช้: go forward|backward [0-100]");
      return;
    }
    if (percent == 0) {
      stopAll("สั่ง go ที่ความเร็ว 0 %");
      return;
    }
    piCleaningActive = false;
    startCleaning();
    const bool forward = tokens[1] == "forward" || tokens[1] == "fw";
    startDrive(forward ? percent : -percent, forward ? percent : -percent, true);
    return;
  }

  Serial.printf("[ERR] ไม่รู้จักคำสั่ง \"%s\" — พิมพ์ ? เพื่อดูรายการ\n", command.c_str());
}

static void checkSafety() {
  const uint32_t now = millis();
  servoA.checkWebTimeout(now);
  servoB.checkWebTimeout(now);

  if (webDriveActive && driveActive && elapsed(lastWebDriveMs, WEB_DRIVE_TIMEOUT_MS)) {
    stopDrive("สัญญาณจอยเว็บขาดเกินเวลาที่กำหนด");
  }

  if (piDriveActive && driveActive && elapsed(lastPiDriveMs, PI_DRIVE_TIMEOUT_MS)) {
    stopDrive("สัญญาณควบคุมจาก Pi ขาดเกินเวลาที่กำหนด");
  }

  if (STOP_CLEANING_ON_PI_LINK_LOSS && piCleaningActive && !piLink.connected()) {
    stopCleaning("UART/heartbeat จาก Pi ขาด");
  }

  if (DRIVE_MAX_ON_MS > 0 && driveActive && elapsed(driveStartedMs, DRIVE_MAX_ON_MS)) {
    if (goMode) stopAll("คำสั่ง go ครบเวลาขับสูงสุด");
    else stopDrive("ครบเวลาขับสูงสุด");
  }

  if (CLEANING_MAX_ON_MS > 0 && suctionOn && elapsed(suctionStartedMs, CLEANING_MAX_ON_MS))
    stopAll("blower ครบเวลาเปิดสูงสุด");
  if (CLEANING_MAX_ON_MS > 0 && brushPercent > 0 &&
      elapsed(brushStartedMs, CLEANING_MAX_ON_MS))
    stopAll("แปรงครบเวลาเปิดสูงสุด");

  const bool anythingOn = driveActive || suctionOn || brushPercent > 0 ||
                          servoA.moving() || servoB.moving();
  if (COMMAND_DEADMAN_MS > 0 && anythingOn && elapsed(lastCommandMs, COMMAND_DEADMAN_MS)) {
    stopAll("ไม่มีคำสั่งใหม่นานเกิน deadman");
    return;
  }

  if (ENABLE_STALL_PROTECTION && encodersReady && driveActive &&
      elapsed(lastStallCheckMs, STALL_CHECK_MS)) {
    const int64_t countL = encoderL.count();
    const int64_t countR = encoderR.count();
    const bool stalledL = motorL.duty() != 0 &&
                          llabs(countL - lastStallCountL) < STALL_COUNT_MIN;
    const bool stalledR = motorR.duty() != 0 &&
                          llabs(countR - lastStallCountR) < STALL_COUNT_MIN;
    if (stalledL || stalledR) {
      stopAll("สงสัย stall — encoder แทบไม่ขยับ");
      return;
    }
    lastStallCountL = countL;
    lastStallCountR = countR;
    lastStallCheckMs = millis();
  }
}

void setup() {
  // Software LOW starts as soon as setup runs. External 10 kOhm pull-downs are still required
  // because GPIOs can float during reset/bootloader time.
  setMotorPinsLow();
  Serial.begin(115200);
  delay(2000);

  Serial.println();
  Serial.println("=== MRC-001 env main: drive + suction + brush + dual servo ===");
  Serial.printf("ESP-IDF %d.%d.%d\n", ESP_IDF_VERSION_MAJOR, ESP_IDF_VERSION_MINOR,
                ESP_IDF_VERSION_PATCH);
  loadServoLimits();

  bool ready = true;
  // Arduino's AUTO clock may choose the 40 MHz XTAL. That cannot produce
  // 20 kHz at 11-bit (40.96 MHz required), so force the 80 MHz APB clock
  // specified by system_architecture.md before attaching any LEDC channel.
  ready &= ledcSetClockSource(LEDC_USE_APB_CLK);
  ready &= motorL.begin(PIN_MOT_L_IN1, PIN_MOT_L_IN2);
  ready &= motorR.begin(PIN_MOT_R_IN1, PIN_MOT_R_IN2);
  if (ENABLE_ENCODERS) {
    encodersReady = encoderL.begin(PIN_ENC_L_A, PIN_ENC_L_B) &&
                    encoderR.begin(PIN_ENC_R_A, PIN_ENC_R_B);
    ready &= encodersReady;
  }
  ready &= ledcAttach(PIN_BRUSH_PWM, BRUSH_PWM_HZ, BRUSH_PWM_BITS);
  ledcWrite(PIN_BRUSH_PWM, 0);
  digitalWrite(PIN_SUCTION_EN, LOW);

  if (!ready) {
    setMotorPinsLow();
    Serial.println("!!! เริ่มต้นฮาร์ดแวร์ไม่สำเร็จ — ทุก output ถูกปิด");
    while (true) delay(1000);
  }

  motorL.brake();
  motorR.brake();
  if (DISPLAY_KIND != DisplayKind::NONE) {
    displayReady = robotDisplay.begin();
    if (displayReady) robotDisplay.showBoot("Starting...");
    else Serial.println("!!! เริ่มต้นจอไม่สำเร็จ — ระบบควบคุมยังทำงานต่อ");
  }
  if (ENABLE_PI_LINK && !piLink.begin())
    Serial.println("!!! เริ่มต้น UART ไป Pi ไม่สำเร็จ");
  if (ENABLE_WEB_CONTROL && !startWebControl())
    Serial.println("!!! เปิด Wi-Fi/web controller ไม่สำเร็จ — Serial ยังใช้งานได้");
  Serial.println("⚠ ใช้กับ DRV8871 x2 · ยกล้อให้ลอยก่อนทดสอบ · ห้ามทดสอบใกล้ขอบโต๊ะ");
  Serial.println("⚠ blower GPIO 21 เป็น ON/OFF เท่านั้น และแปรงต้องต่อราง 5 V");
  Serial.println("⚠ Servo A/B ใช้ GPIO 17/18 · ไฟ 5-6 V แยก · ทดสอบแยกเมื่อฮอร์นไม่ผูกกัน");
  printHelp();
  lastCommandMs = millis();
  refreshDisplay();
}

void loop() {
  if (webReady) webServer.handleClient();
  servoA.update();
  servoB.update();

  if (ENABLE_PI_LINK) {
    PiPacket packet;
    while (piLink.poll(&packet)) handlePiPacket(packet);
    if (elapsed(lastPiTelemetryMs, PI_TELEMETRY_INTERVAL_MS)) {
      piLink.sendTelemetry(driveActive, driveLeftPercent, driveRightPercent,
                           suctionOn, brushPercent);
      lastPiTelemetryMs = millis();
    }
  }

  static String buffer;
  while (Serial.available()) {
    const char character = Serial.read();
    if (character == '\n' || character == '\r') {
      if (buffer.length()) {
        handleCommand(buffer);
        buffer = "";
      }
    } else if (buffer.length() < 96) {
      buffer += character;
    } else {
      buffer = "";
      stopAll("คำสั่งยาวเกิน buffer");
    }
  }

  checkSafety();
  static uint32_t lastDisplayRefreshMs = 0;
  if (elapsed(lastDisplayRefreshMs, 500)) {
    refreshDisplay();
    lastDisplayRefreshMs = millis();
  }
  delay(10);
}
