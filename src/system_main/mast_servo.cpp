#include "mast_servo.h"

#include "config.h"

void MastServo::begin(int pin, int bottomUs, int topUs) {
  pin_ = pin;
  pinMode(pin_, OUTPUT);
  digitalWrite(pin_, LOW);
  setLimits(bottomUs, topUs);
}

int MastServo::pulseMinimum() const { return min(bottomUs_, topUs_); }

int MastServo::pulseMaximum() const { return max(bottomUs_, topUs_); }

int MastServo::percentToUs(int percent) const {
  percent = constrain(percent, 0, 100);
  return bottomUs_ +
         static_cast<int>((static_cast<long>(topUs_ - bottomUs_) * percent) / 100L);
}

int MastServo::usToPercent(int pulseUs) const {
  const long span = topUs_ - bottomUs_;
  if (span == 0) return 0;
  const long offset = static_cast<long>(pulseUs - bottomUs_) * 100L;
  return constrain(static_cast<int>(offset / span), 0, 100);
}

int MastServo::usToDuty(int pulseUs) const {
  constexpr uint32_t periodUs = 1000000UL / SERVO_PWM_HZ;
  return static_cast<int>((static_cast<uint32_t>(pulseUs) * SERVO_PWM_MAX + periodUs / 2) /
                          periodUs);
}

bool MastServo::attachAtMiddle() {
  if (attached_) return true;
  currentUs_ = percentToUs(SERVO_START_PERCENT);
  targetUs_ = currentUs_;
  jogDirection_ = 0;
  webMotionActive_ = false;
  if (!ledcAttach(pin_, SERVO_PWM_HZ, SERVO_PWM_BITS)) return false;
  attached_ = true;
  ledcWrite(pin_, usToDuty(currentUs_));
  return true;
}

void MastServo::detach(const char* reason) {
  if (attached_) {
    ledcDetach(pin_);
    pinMode(pin_, OUTPUT);
    digitalWrite(pin_, LOW);
  }
  attached_ = false;
  jogDirection_ = 0;
  webMotionActive_ = false;
  targetUs_ = currentUs_;
  Serial.printf("[SERVO GPIO %d OFF] %s\n", pin_, reason);
}

bool MastServo::jog(int direction) {
  if (!attached_ || direction < -1 || direction > 1) return false;
  if (direction == 0) {
    stopHold("ปล่อยปุ่ม");
    return true;
  }
  jogDirection_ = direction;
  webMotionActive_ = true;
  lastWebCommandMs_ = millis();
  return true;
}

bool MastServo::moveToPercent(int percent) {
  if (!attached_ || percent < 0 || percent > 100) return false;
  jogDirection_ = 0;
  targetUs_ = percentToUs(percent);
  webMotionActive_ = true;
  lastWebCommandMs_ = millis();
  return true;
}

void MastServo::stopHold(const char* reason) {
  jogDirection_ = 0;
  webMotionActive_ = false;
  targetUs_ = currentUs_;
  Serial.printf("[SERVO GPIO %d HOLD] %s · %d %% (%d us)\n",
                pin_, reason, currentPercent(), currentUs_);
}

void MastServo::update() {
  const uint32_t now = millis();
  if (!attached_ || now - lastUpdateMs_ < SERVO_UPDATE_MS) return;
  lastUpdateMs_ = now;

  if (jogDirection_ != 0) {
    const int pulseSignTowardTop = topUs_ > bottomUs_ ? 1 : -1;
    const int nextTarget = constrain(
        targetUs_ + jogDirection_ * pulseSignTowardTop * SERVO_SLEW_US_PER_STEP,
        pulseMinimum(), pulseMaximum());
    if (nextTarget == targetUs_ && currentUs_ == targetUs_) {
      jogDirection_ = 0;
      webMotionActive_ = false;
    } else {
      targetUs_ = nextTarget;
    }
  }

  if (currentUs_ < targetUs_)
    currentUs_ = min(currentUs_ + SERVO_SLEW_US_PER_STEP, targetUs_);
  else if (currentUs_ > targetUs_)
    currentUs_ = max(currentUs_ - SERVO_SLEW_US_PER_STEP, targetUs_);

  ledcWrite(pin_, usToDuty(currentUs_));
  if (currentUs_ == targetUs_ && jogDirection_ == 0) webMotionActive_ = false;
}

void MastServo::checkWebTimeout(uint32_t nowMs) {
  if (attached_ && webMotionActive_ && nowMs - lastWebCommandMs_ > SERVO_WEB_TIMEOUT_MS)
    stopHold("heartbeat เว็บขาด");
}

void MastServo::refreshWebHeartbeat(uint32_t nowMs) {
  if (webMotionActive_) lastWebCommandMs_ = nowMs;
}

void MastServo::setLimits(int bottomUs, int topUs) {
  bottomUs_ = bottomUs;
  topUs_ = topUs;
  jogDirection_ = 0;
  webMotionActive_ = false;
  if (attached_) {
    targetUs_ = constrain(currentUs_, pulseMinimum(), pulseMaximum());
  } else {
    currentUs_ = percentToUs(SERVO_START_PERCENT);
    targetUs_ = currentUs_;
  }
}

int MastServo::direction() const {
  if (jogDirection_ != 0) return jogDirection_;
  if (currentUs_ == targetUs_) return 0;
  return ((targetUs_ - currentUs_) * (topUs_ - bottomUs_) > 0) ? 1 : -1;
}

int MastServo::currentPercent() const { return usToPercent(currentUs_); }

int MastServo::targetPercent() const { return usToPercent(targetUs_); }
