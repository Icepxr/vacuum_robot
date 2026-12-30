#include <Arduino.h>
#include <SPI.h>
#include <Adafruit_GC9A01A.h>
#include <math.h>

// Standalone ESP32 (not the project's ESP32-S3 robot pin map).
constexpr int LCD_SCK = 18;
constexpr int LCD_MOSI = 23;
constexpr int LCD_CS = 21;
constexpr int LCD_DC = 22;
constexpr int LCD_RST = 19;
// VCC and BL -> 3V3, GND -> GND.
Adafruit_GC9A01A lcd(LCD_CS, LCD_DC, LCD_RST);
const uint16_t colors[] = {GC9A01A_RED, GC9A01A_GREEN, GC9A01A_BLUE,
                          GC9A01A_WHITE, GC9A01A_BLACK};
const char* names[] = {"RED", "GREEN", "BLUE", "WHITE", "BLACK"};
uint32_t stageStart = 0;
uint32_t lastFrame = 0;
uint8_t stage = 0;
uint16_t frame = 0;

void centered(const char* text, int y, uint16_t color, uint8_t size) {
  int16_t x1, y1;
  uint16_t w, h;
  lcd.setTextSize(size);
  lcd.setTextColor(color);
  lcd.getTextBounds(text, 0, y, &x1, &y1, &w, &h);
  lcd.setCursor((240 - static_cast<int>(w)) / 2 - x1, y);
  lcd.print(text);
}

void drawStage() {
  Serial.printf("GC9A01 test stage=%u uptime=%lu ms\n", stage,
                static_cast<unsigned long>(millis()));
  if (stage < 5) {
    lcd.fillScreen(colors[stage]);
    centered(names[stage], 108, stage == 4 ? GC9A01A_WHITE : GC9A01A_BLACK, 3);
  } else if (stage == 5) {
    const uint16_t bars[] = {GC9A01A_RED, GC9A01A_YELLOW, GC9A01A_GREEN,
                            GC9A01A_CYAN, GC9A01A_BLUE, GC9A01A_MAGENTA};
    for (int i = 0; i < 6; ++i) lcd.fillRect(i * 40, 0, 40, 240, bars[i]);
    lcd.fillRect(32, 94, 176, 54, GC9A01A_BLACK);
    centered("GC9A01", 100, GC9A01A_WHITE, 3);
    centered("240 x 240", 130, GC9A01A_WHITE, 2);
    lcd.drawCircle(120, 120, 118, GC9A01A_WHITE);
  } else {
    lcd.fillScreen(GC9A01A_BLACK);
    lcd.drawCircle(120, 120, 118, GC9A01A_WHITE);
    lcd.drawCircle(120, 120, 96, GC9A01A_CYAN);
    lcd.drawFastHLine(12, 120, 216, GC9A01A_BLUE);
    lcd.drawFastVLine(120, 12, 216, GC9A01A_BLUE);
    centered("SPI DISPLAY", 65, GC9A01A_WHITE, 2);
    centered("RUNNING", 153, GC9A01A_GREEN, 2);
    frame = 0;
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("Standalone ESP32 GC9A01 240x240 test");
  Serial.println("CLK=18 DIN=23 CS=21 DC=22 RST=19 BL=3V3");
  SPI.begin(LCD_SCK, -1, LCD_MOSI, LCD_CS);
  lcd.begin(20000000);
  lcd.setRotation(0);
  lcd.setTextWrap(false);
  drawStage();
  stageStart = millis();
}

void loop() {
  uint32_t now = millis();
  if (now - stageStart >= (stage == 6 ? 6000UL : 1500UL)) {
    stage = (stage + 1) % 7;
    stageStart = now;
    drawStage();
  }
  if (stage == 6 && now - lastFrame >= 50) {
    lastFrame = now;
    lcd.fillRect(72, 100, 96, 32, GC9A01A_BLACK);
    char counter[12];
    snprintf(counter, sizeof(counter), "%u", frame++);
    centered(counter, 104, GC9A01A_YELLOW, 3);
    // Moving dot across the lower half of the screen.
    lcd.fillRect(52, 182, 136, 16, GC9A01A_BLACK);
    lcd.fillCircle(60 + (frame % 120), 190, 5, GC9A01A_MAGENTA);
  }
  delay(1);
}
