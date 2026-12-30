#pragma once

#include <Arduino.h>

#include "config.h"

enum class PiPacketType : uint8_t {
  INVALID,
  HEARTBEAT,
  NETWORK,
  DRIVE,
  CLEANING,
  STOP_ALL,
};

struct PiPacket {
  PiPacketType type = PiPacketType::INVALID;
  uint32_t sequence = 0;
  int leftPercent = 0;
  int rightPercent = 0;
  bool suction = false;
  int brushPercent = 0;
  String networkStatus;
  String networkLabel;
  String ipAddress;
  uint16_t webPort = 0;
  int rssi = 0;
};

class PiLink {
 public:
  bool begin();
  bool poll(PiPacket* packet);
  void sendAck(uint32_t sequence, const char* result);
  void sendTelemetry(bool driveActive, int leftPercent, int rightPercent,
                     bool suctionOn, int brushPercent);
  bool connected() const;
  uint32_t lastReceiveMs() const { return lastReceiveMs_; }

 private:
  HardwareSerial uart_{0};
  String receiveBuffer_;
  uint32_t lastReceiveMs_ = 0;
  uint32_t telemetrySequence_ = 0;

  bool parseLine(const String& line, PiPacket* packet);
  void sendPayload(const String& prefix, const String& payload);
};

uint8_t protocolCrc8(const char* data, size_t length);
