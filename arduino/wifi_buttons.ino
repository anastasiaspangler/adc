#include <Arduino.h>
#include <WiFiS3.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// WiFi + server
const char* WIFI_SSID = "SSID";
const char* WIFI_PASS = "PASSWORD";
const char* SERVER_HOST = "10.0.0.141";
const uint16_t SERVER_PORT = 5001;
const char* POST_PATH = "/api/test";
const char* GET_PATH  = "/screen";

// Buttons + LEDs
const uint8_t BTN[4] = {2, 6, 9, 12};    // 1:yellow, 2:blue, 3:green, 4:red
const uint8_t LED[4] = {3, 7, 10, 13};

const uint16_t DEBOUNCE_MS = 15;
const uint16_t FLASH_MS    = 1000;
const uint16_t REVERT_MS   = 2000;

bool lastRead[4] = {HIGH,HIGH,HIGH,HIGH};
bool stable[4]   = {HIGH,HIGH,HIGH,HIGH};
unsigned long tEdge[4] = {0,0,0,0};
unsigned long ledOffAt[4] = {0,0,0,0};

// LCDs
LiquidCrystal_I2C lcdBlue (0x23, 16, 2); // button #2
LiquidCrystal_I2C lcdGreen(0x26, 16, 2); // button #3
LiquidCrystal_I2C lcdRed  (0x27, 16, 2); // button #4

// revert timers per screen: 0=none
unsigned long revertAtBlue = 0, revertAtGreen = 0, revertAtRed = 0;

void ensureWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.disconnect();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 10000) delay(100);
}

void lcdDefault() {
  lcdBlue.clear();  lcdBlue.setCursor(0,0);  lcdBlue.print("blue");
  lcdGreen.clear(); lcdGreen.setCursor(0,0); lcdGreen.print("green");
  lcdRed.clear();   lcdRed.setCursor(0,0);   lcdRed.print("red");
}

void lcdShow(LiquidCrystal_I2C& lcd, const String& s) {
  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print(s);
}

void postButton(uint8_t b) {
  ensureWiFi();
  if (WiFi.status() != WL_CONNECTED) return;
  WiFiClient c;
  if (!c.connect(SERVER_HOST, SERVER_PORT)) return;

  String body = String("{\"button\":") + b + "}";
  c.print(String("POST ") + POST_PATH + " HTTP/1.1\r\n");
  c.print(String("Host: ") + SERVER_HOST + "\r\n");
  c.print("Content-Type: application/json\r\n");
  c.print("Connection: close\r\n");
  c.print("Content-Length: "); c.print(body.length()); c.print("\r\n\r\n");
  c.print(body);

  unsigned long t0 = millis();
  while (c.connected() && millis() - t0 < 400) { while (c.available()) c.read(); }
  c.stop();
}

String fetchScreen(uint8_t b) {
  ensureWiFi();
  if (WiFi.status() != WL_CONNECTED) return "";
  WiFiClient c;
  if (!c.connect(SERVER_HOST, SERVER_PORT)) return "";
  String path = String(GET_PATH) + "?name=" + b;
  c.print(String("GET ") + path + " HTTP/1.1\r\n");
  c.print(String("Host: ") + SERVER_HOST + "\r\n");
  c.print("Connection: close\r\n\r\n");

  String resp;
  unsigned long t0 = millis();
  while (millis() - t0 < 1500) {
    while (c.available()) resp += (char)c.read();
    if (!c.connected()) break;
  }
  c.stop();

  int m = resp.indexOf("\"message\"");
  if (m < 0) return "";
  int q1 = resp.indexOf('\"', resp.indexOf(':', m) + 1);
  int q2 = resp.indexOf('\"', q1 + 1);
  if (q1 < 0 || q2 < 0) return "";
  return resp.substring(q1 + 1, q2);
}

void setup() {
  for (int i=0;i<4;i++) {
    pinMode(BTN[i], INPUT_PULLUP);
    pinMode(LED[i], OUTPUT);
    digitalWrite(LED[i], LOW);
  }
  Serial.begin(115200);

  Wire.begin();
  lcdBlue.init();  lcdBlue.backlight();
  lcdGreen.init(); lcdGreen.backlight();
  lcdRed.init();   lcdRed.backlight();
  lcdDefault();

  ensureWiFi();
}

void loop() {
  unsigned long now = millis();

  // buttons
  for (int i=0;i<4;i++) {
    bool r = digitalRead(BTN[i]);
    if (r != lastRead[i]) { lastRead[i] = r; tEdge[i] = now; }
    if ((now - tEdge[i]) >= DEBOUNCE_MS && r != stable[i]) {
      stable[i] = r;
      if (r == LOW) {
        digitalWrite(LED[i], HIGH);
        ledOffAt[i] = now + FLASH_MS;

        uint8_t btn = i + 1;
        postButton(btn);

        // Only screens for 2,3,4
        if (btn == 2) {
          String msg = fetchScreen(btn); if (msg == "") msg = "success";
          lcdShow(lcdBlue, msg); revertAtBlue = now + REVERT_MS;
        } else if (btn == 3) {
          String msg = fetchScreen(btn); if (msg == "") msg = "success";
          lcdShow(lcdGreen, msg); revertAtGreen = now + REVERT_MS;
        } else if (btn == 4) {
          String msg = fetchScreen(btn); if (msg == "") msg = "success";
          lcdShow(lcdRed, msg); revertAtRed = now + REVERT_MS;
        }
      }
    }
  }

  // LED timeouts
  for (int i=0;i<4;i++) {
    if (ledOffAt[i] && (long)(now - ledOffAt[i]) >= 0) {
      digitalWrite(LED[i], LOW);
      ledOffAt[i] = 0;
    }
  }

  // LCD revert timers
  if (revertAtBlue  && (long)(now - revertAtBlue)  >= 0) { lcdBlue.clear();  lcdBlue.setCursor(0,0);  lcdBlue.print("blue");  revertAtBlue  = 0; }
  if (revertAtGreen && (long)(now - revertAtGreen) >= 0) { lcdGreen.clear(); lcdGreen.setCursor(0,0); lcdGreen.print("green"); revertAtGreen = 0; }
  if (revertAtRed   && (long)(now - revertAtRed)   >= 0) { lcdRed.clear();   lcdRed.setCursor(0,0);   lcdRed.print("red");   revertAtRed   = 0; }
}
