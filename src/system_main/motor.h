#pragma once

#include <Arduino.h>
#include "config.h"

class DriveMotor {
 public:
  bool begin(int pinIn1, int pinIn2);
  void setDuty(int permille);
  void brake();
  int duty() const { return duty_; }

 private:
  int pin1_ = -1;
  int pin2_ = -1;
  int duty_ = 0;
};

