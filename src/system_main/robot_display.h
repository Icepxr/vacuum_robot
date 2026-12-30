#pragma once

#include <Arduino.h>

#include "config.h"

class RobotDisplay {
 public:
  bool begin();
  void showBoot(const char* message);
  void showNetwork(const String& status, const String& label, const String& ip,
                   uint16_t port, int rssi, bool piLinked);

 private:
  bool ready_ = false;
  DisplayKind activeKind_ = DisplayKind::NONE;
  String lastSignature_;
};
