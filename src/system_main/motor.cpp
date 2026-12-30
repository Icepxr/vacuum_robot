#include "motor.h"

bool DriveMotor::begin(int pinIn1, int pinIn2) {
  pin1_ = pinIn1;
  pin2_ = pinIn2;
  if (!ledcAttach(pin1_, DRIVE_PWM_HZ, DRIVE_PWM_BITS)) return false;
  if (!ledcAttach(pin2_, DRIVE_PWM_HZ, DRIVE_PWM_BITS)) return false;
  setDuty(0);
  return true;
}

void DriveMotor::setDuty(int permille) {
  permille = constrain(permille, -1000, 1000);
  duty_ = permille;
  const int raw = (abs(permille) * DRIVE_PWM_MAX) / 1000;
  if (permille >= 0) {
    ledcWrite(pin1_, raw);
    ledcWrite(pin2_, 0);
  } else {
    ledcWrite(pin1_, 0);
    ledcWrite(pin2_, raw);
  }
}

void DriveMotor::brake() {
  duty_ = 0;
  ledcWrite(pin1_, DRIVE_PWM_MAX);
  ledcWrite(pin2_, DRIVE_PWM_MAX);
}

