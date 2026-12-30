#include "robot_display.h"

#include <Adafruit_GC9A01A.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <SPI.h>
#include <Wire.h>

#include "config.h"

namespace {

SPIClass displaySpi(FSPI);
Adafruit_GC9A01A roundTft(&displaySpi, PIN_TFT_DC, PIN_TFT_CS, PIN_TFT_RST);
Adafruit_SSD1306 oled(128, 64, &Wire, -1);

String clipped(const String& value, size_t maximum) {
  return value.length() <= maximum ? value : value.substring(0, maximum);
}

}  // namespace

bool RobotDisplay::begin() {
  if (DISPLAY_KIND == DisplayKind::NONE) return false;
  activeKind_ = DISPLAY_KIND;
  if (activeKind_ == DisplayKind::AUTO) {
    Wire.begin(PIN_OLED_SDA, PIN_OLED_SCL);
    Wire.beginTransmission(OLED_I2C_ADDRESS);
    activeKind_ = Wire.endTransmission() == 0 ? DisplayKind::SSD1306_OLED
                                               : DisplayKind::GC9A01_TFT;
  }
  if (activeKind_ == DisplayKind::GC9A01_TFT) {
    displaySpi.begin(PIN_TFT_SCK, -1, PIN_TFT_MOSI, PIN_TFT_CS);
    roundTft.begin();
    roundTft.setRotation(0);
    roundTft.fillScreen(GC9A01A_BLACK);
    ready_ = true;
  } else {
    Wire.begin(PIN_OLED_SDA, PIN_OLED_SCL);
    ready_ = oled.begin(SSD1306_SWITCHCAPVCC, OLED_I2C_ADDRESS, true, false);
    if (ready_) oled.clearDisplay();
  }
  return ready_;
}

void RobotDisplay::showBoot(const char* message) {
  if (!ready_) return;
  if (activeKind_ == DisplayKind::GC9A01_TFT) {
    roundTft.fillScreen(GC9A01A_BLACK);
    roundTft.setTextWrap(false);
    roundTft.setTextColor(GC9A01A_CYAN);
    roundTft.setTextSize(3);
    roundTft.setCursor(49, 80);
    roundTft.print("MRC-001");
    roundTft.setTextColor(GC9A01A_WHITE);
    roundTft.setTextSize(2);
    roundTft.setCursor(36, 125);
    roundTft.print(clipped(message, 16));
  } else {
    oled.clearDisplay();
    oled.setTextColor(SSD1306_WHITE);
    oled.setTextSize(2);
    oled.setCursor(0, 0);
    oled.println("MRC-001");
    oled.setTextSize(1);
    oled.println(message);
    oled.display();
  }
}

void RobotDisplay::showNetwork(const String& status, const String& label,
                               const String& ip, uint16_t port, int rssi,
                               bool piLinked) {
  if (!ready_) return;
  String signature = status + '|' + label + '|' + ip + '|' + port + '|' + rssi +
                     '|' + (piLinked ? '1' : '0');
  if (signature == lastSignature_) return;
  lastSignature_ = signature;

  const bool online = status == "CONNECTED" || status == "AP";
  const String url = online ? ip + ':' + String(port) : "Waiting for IP";
  if (activeKind_ == DisplayKind::GC9A01_TFT) {
    roundTft.fillScreen(GC9A01A_BLACK);
    roundTft.setTextWrap(false);
    roundTft.setTextSize(2);
    roundTft.setTextColor(online ? GC9A01A_GREEN : GC9A01A_YELLOW);
    roundTft.setCursor(48, 38);
    roundTft.print(clipped(status, 12));
    roundTft.setTextColor(GC9A01A_WHITE);
    roundTft.setCursor(35, 78);
    roundTft.print(clipped(label, 17));
    roundTft.setTextColor(GC9A01A_CYAN);
    roundTft.setCursor(20, 116);
    roundTft.print(clipped(url, 21));
    roundTft.setTextColor(GC9A01A_WHITE);
    roundTft.setCursor(38, 154);
    roundTft.printf("WiFi %d dBm", rssi);
    roundTft.setTextColor(piLinked ? GC9A01A_GREEN : GC9A01A_RED);
    roundTft.setCursor(57, 190);
    roundTft.print(piLinked ? "PI LINK OK" : "PI LINK LOST");
  } else {
    oled.clearDisplay();
    oled.setTextColor(SSD1306_WHITE);
    oled.setTextSize(1);
    oled.setCursor(0, 0);
    oled.println(clipped(status + " " + label, 21));
    oled.println(clipped(url, 21));
    oled.printf("WiFi: %d dBm\n", rssi);
    oled.println(piLinked ? "PI LINK: OK" : "PI LINK: LOST");
    oled.display();
  }
}
