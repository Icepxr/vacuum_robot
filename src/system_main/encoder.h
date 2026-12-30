#pragma once

#include <Arduino.h>
#include <driver/pulse_cnt.h>
#include "config.h"

class DriveEncoder {
 public:
  bool begin(int pinA, int pinB, bool invert = false);
  int64_t count();
  void zero();

 private:
  static bool IRAM_ATTR onReach(pcnt_unit_handle_t unit,
                                const pcnt_watch_event_data_t* eventData,
                                void* context);

  pcnt_unit_handle_t unit_ = nullptr;
  portMUX_TYPE mux_ = portMUX_INITIALIZER_UNLOCKED;
  volatile int64_t accumulated_ = 0;
};

