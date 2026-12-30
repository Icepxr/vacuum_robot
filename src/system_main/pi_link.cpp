#include "pi_link.h"

namespace {

bool parseInteger(const String& value, long minimum, long maximum, long* parsed) {
  if (!value.length()) return false;
  char* end = nullptr;
  const long number = strtol(value.c_str(), &end, 10);
  if (end == value.c_str() || *end != '\0' || number < minimum || number > maximum)
    return false;
  *parsed = number;
  return true;
}

int splitCsv(const String& input, String* fields, int capacity) {
  int count = 0;
  int start = 0;
  for (int index = 0; index <= static_cast<int>(input.length()); ++index) {
    if (index == static_cast<int>(input.length()) || input[index] == ',') {
      if (count >= capacity) return capacity + 1;
      fields[count++] = input.substring(start, index);
      start = index + 1;
    }
  }
  return count;
}

bool isIpv4Text(const String& value) {
  if (value == "-") return true;
  int dots = 0;
  int digits = 0;
  for (size_t i = 0; i < value.length(); ++i) {
    const char c = value[i];
    if (c == '.') {
      if (digits == 0) return false;
      ++dots;
      digits = 0;
    } else if (isDigit(c)) {
      if (++digits > 3) return false;
    } else {
      return false;
    }
  }
  return dots == 3 && digits > 0;
}

}  // namespace

uint8_t protocolCrc8(const char* data, size_t length) {
  uint8_t crc = 0;
  for (size_t i = 0; i < length; ++i) {
    crc ^= static_cast<uint8_t>(data[i]);
    for (uint8_t bit = 0; bit < 8; ++bit)
      crc = (crc & 0x80) ? static_cast<uint8_t>((crc << 1) ^ 0x07)
                         : static_cast<uint8_t>(crc << 1);
  }
  return crc;
}

bool PiLink::begin() {
  receiveBuffer_.reserve(PI_UART_MAX_LINE);
  uart_.begin(PI_UART_BAUD, SERIAL_8N1, PIN_PI_UART_RX, PIN_PI_UART_TX);
  return true;
}

bool PiLink::connected() const {
  return lastReceiveMs_ != 0 && millis() - lastReceiveMs_ <= 1500;
}

bool PiLink::poll(PiPacket* packet) {
  while (uart_.available()) {
    const char character = static_cast<char>(uart_.read());
    if (character == '\n' || character == '\r') {
      if (receiveBuffer_.length()) {
        const String line = receiveBuffer_;
        receiveBuffer_ = "";
        if (parseLine(line, packet)) {
          lastReceiveMs_ = millis();
          return true;
        }
      }
    } else if (receiveBuffer_.length() < PI_UART_MAX_LINE) {
      receiveBuffer_ += character;
    } else {
      receiveBuffer_ = "";
    }
  }
  return false;
}

bool PiLink::parseLine(const String& line, PiPacket* packet) {
  if (!packet || line.length() < 6 || line[0] != '$') return false;
  const int star = line.lastIndexOf('*');
  if (star <= 1 || star + 3 != static_cast<int>(line.length())) return false;

  const String payload = line.substring(1, star);
  const String crcText = line.substring(star + 1);
  char* crcEnd = nullptr;
  const long suppliedCrc = strtol(crcText.c_str(), &crcEnd, 16);
  if (crcEnd == crcText.c_str() || *crcEnd != '\0' || suppliedCrc < 0 || suppliedCrc > 255)
    return false;
  if (protocolCrc8(payload.c_str(), payload.length()) != static_cast<uint8_t>(suppliedCrc))
    return false;

  String fields[8];
  const int count = splitCsv(payload, fields, 8);
  if (count < 2 || count > 8) return false;
  long sequence = 0;
  if (!parseInteger(fields[1], 0, 2147483647L, &sequence)) return false;

  PiPacket parsed;
  parsed.sequence = static_cast<uint32_t>(sequence);
  if (fields[0] == "H" && count == 2) {
    parsed.type = PiPacketType::HEARTBEAT;
  } else if (fields[0] == "X" && count == 2) {
    parsed.type = PiPacketType::STOP_ALL;
  } else if (fields[0] == "D" && count == 4) {
    long left = 0;
    long right = 0;
    if (!parseInteger(fields[2], -100, 100, &left) ||
        !parseInteger(fields[3], -100, 100, &right))
      return false;
    parsed.type = PiPacketType::DRIVE;
    parsed.leftPercent = static_cast<int>(left);
    parsed.rightPercent = static_cast<int>(right);
  } else if (fields[0] == "C" && count == 4) {
    long suction = 0;
    long brush = 0;
    if (!parseInteger(fields[2], 0, 1, &suction) ||
        !parseInteger(fields[3], 0, BRUSH_MAX_PCT, &brush))
      return false;
    parsed.type = PiPacketType::CLEANING;
    parsed.suction = suction == 1;
    parsed.brushPercent = static_cast<int>(brush);
  } else if (fields[0] == "N" && count == 7) {
    long port = 0;
    long rssi = 0;
    if ((fields[2] != "CONNECTED" && fields[2] != "CONNECTING" &&
         fields[2] != "DISCONNECTED" && fields[2] != "AP") ||
        !isIpv4Text(fields[3]) || !parseInteger(fields[4], 0, 65535, &port) ||
        !parseInteger(fields[5], -127, 0, &rssi))
      return false;
    // Field 6 is a display-safe network label (no commas, maximum 24 chars).
    if (!fields[6].length() || fields[6].length() > 24) return false;
    parsed.type = PiPacketType::NETWORK;
    parsed.networkStatus = fields[2];
    parsed.ipAddress = fields[3];
    parsed.webPort = static_cast<uint16_t>(port);
    parsed.rssi = static_cast<int>(rssi);
    parsed.networkLabel = fields[6];
  } else {
    return false;
  }

  *packet = parsed;
  return true;
}

void PiLink::sendPayload(const String& prefix, const String& payload) {
  const uint8_t crc = protocolCrc8(payload.c_str(), payload.length());
  uart_.print(prefix);
  uart_.print(payload);
  uart_.printf("*%02X\n", crc);
}

void PiLink::sendAck(uint32_t sequence, const char* result) {
  String payload = "A,";
  payload += sequence;
  payload += ',';
  payload += result;
  sendPayload("#", payload);
}

void PiLink::sendTelemetry(bool driveActive, int leftPercent, int rightPercent,
                           bool suctionOn, int brushPercent) {
  String payload = "T,";
  payload += ++telemetrySequence_;
  payload += ',';
  payload += driveActive ? 1 : 0;
  payload += ',';
  payload += leftPercent;
  payload += ',';
  payload += rightPercent;
  payload += ',';
  payload += suctionOn ? 1 : 0;
  payload += ',';
  payload += brushPercent;
  sendPayload("#", payload);
}
