#pragma once

#include <Arduino.h>

class MastServo {
 public:
  void begin(int pin, int bottomUs, int topUs);
  bool attachAtMiddle();
  void detach(const char* reason);
  bool jog(int direction);
  bool moveToPercent(int percent);
  void stopHold(const char* reason);
  void update();
  void checkWebTimeout(uint32_t nowMs);
  void refreshWebHeartbeat(uint32_t nowMs);
  void setLimits(int bottomUs, int topUs);

  bool attached() const { return attached_; }
  bool moving() const { return attached_ && (jogDirection_ != 0 || currentUs_ != targetUs_); }
  int direction() const;
  int currentUs() const { return currentUs_; }
  int targetUs() const { return targetUs_; }
  int currentPercent() const;
  int targetPercent() const;
  int bottomUs() const { return bottomUs_; }
  int topUs() const { return topUs_; }

 private:
  int pin_ = -1;
  int bottomUs_ = 1500;
  int topUs_ = 1500;
  int currentUs_ = 1500;
  int targetUs_ = 1500;
  int jogDirection_ = 0;
  bool attached_ = false;
  bool webMotionActive_ = false;
  uint32_t lastUpdateMs_ = 0;
  uint32_t lastWebCommandMs_ = 0;

  int pulseMinimum() const;
  int pulseMaximum() const;
  int percentToUs(int percent) const;
  int usToPercent(int pulseUs) const;
  int usToDuty(int pulseUs) const;
};
