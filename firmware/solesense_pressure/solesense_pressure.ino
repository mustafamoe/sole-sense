// SoleSense pressure-head bench firmware
//
// Reads the 49E Hall sensor in the pressure head, tares it, turns the reading
// into grams-force from a calibration table you measure on a balance, and
// shows/logs the result. Board: ESP32-WROOM-32 dev board ("ESP32 Dev Module").
// Pin map: hardware/docs/WIRING_AND_CALIBRATION.md.
//
// Only the Hall sensor is required. The OLED and microSD card are used if they
// are present and skipped if not, so the head can be tested on the bench with
// three wires (3V3, GND, OUT -> GPIO34).
//
// Serial monitor: 115200 baud, line ending "Newline". Type h for commands.

#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <Preferences.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <math.h>

// ---------- Pins (reference wiring) ----------
constexpr uint8_t PIN_HALL = 34;        // ADC1, input only. Harness pin 3.
constexpr uint8_t PIN_MOTOR_GATE = 25;  // Harness pin 4. Held low: no vibration.
constexpr uint8_t PIN_BUTTON = 27;      // Tactile switch to GND.
constexpr uint8_t PIN_SD_CS = 5;        // SD on VSPI: SCK 18, MISO 19, MOSI 23.
constexpr uint8_t PIN_SDA = 21;
constexpr uint8_t PIN_SCL = 22;

// ---------- Sampling ----------
constexpr int OVERSAMPLE = 64;              // ADC reads averaged per sample
constexpr float EMA_ALPHA = 0.2f;           // extra smoothing at 100 Hz
constexpr uint32_t SAMPLE_MS = 10;          // 100 Hz filter update
constexpr uint32_t REPORT_MS = 50;          // 20 Hz serial / SD output
constexpr uint32_t DISPLAY_MS = 100;        // 10 Hz display refresh
constexpr uint32_t AVERAGE_MS = 2000;       // hold time for tare / cal points

// ---------- Head detection on GPIO34 ----------
// Pressure head: 49E idles at about half supply plus the magnet's field.
// Vibration head: 10 kOhm ID resistor holds the pin near 0 V.
constexpr float VIB_HEAD_MAX_MV = 400;
constexpr float PRESSURE_MIN_MV = 900;
constexpr float PRESSURE_MAX_MV = 2500;
constexpr float ADC_GOOD_MIN_MV = 150;      // ESP32 ADC useful window at 11 dB
constexpr float ADC_GOOD_MAX_MV = 2450;

constexpr int MAX_POINTS = 16;

Adafruit_SSD1306 oled(128, 64, &Wire, -1);
bool haveOled = false;
bool haveSd = false;
Preferences prefs;

// ---------- Calibration table ----------
// Points are (Hall mV change from tare, applied gf). (0, 0) is implicit: it is
// the tare. Repeated loads at the same gf are averaged, so five cycles at
// "p 10" give one averaged 10 gf point.
struct Calibration {
  int n = 0;
  float dmv[MAX_POINTS];
  float gf[MAX_POINTS];
  uint16_t count[MAX_POINTS];
} cal;

float tareMv = NAN;
float filtMv = NAN;      // filtered Hall voltage
bool streaming = true;   // print dmV/gf lines for the serial plotter
bool logging = false;
File logFile;
uint32_t lastFlush = 0;

enum Head { HEAD_NONE, HEAD_PRESSURE, HEAD_VIBRATION, HEAD_UNKNOWN };
struct Stats { float mean, sd, minv, maxv; int n; };

void drawMessage(const char *big, const char *small);

// ------------------------------------------------------------------ sensing
float readHallMv() {
  uint32_t sum = 0;
  for (int i = 0; i < OVERSAMPLE; i++) sum += analogReadMilliVolts(PIN_HALL);
  return sum / (float)OVERSAMPLE;
}

void updateFilter() {
  float mv = readHallMv();
  filtMv = isnan(filtMv) ? mv : filtMv + EMA_ALPHA * (mv - filtMv);
}

Head detectHead(float mv) {
  if (isnan(mv)) return HEAD_NONE;
  if (mv < VIB_HEAD_MAX_MV) return HEAD_VIBRATION;
  if (mv >= PRESSURE_MIN_MV && mv <= PRESSURE_MAX_MV) return HEAD_PRESSURE;
  return HEAD_UNKNOWN;
}

const char *headName(Head h) {
  switch (h) {
    case HEAD_PRESSURE: return "PRESSURE";
    case HEAD_VIBRATION: return "VIB/NO HEAD";
    case HEAD_UNKNOWN: return "CHECK SENSOR";
    default: return "---";
  }
}

// Average the filtered signal for a fixed time while the probe is held still.
Stats averageFor(uint32_t ms, const char *what) {
  drawMessage(what, "hold still");
  double sum = 0, sum2 = 0;
  float mn = 1e9, mx = -1e9;
  int n = 0;
  uint32_t start = millis(), next = start;
  while (millis() - start < ms) {
    if ((int32_t)(millis() - next) >= 0) {
      next += SAMPLE_MS;
      updateFilter();
      sum += filtMv; sum2 += (double)filtMv * filtMv; n++;
      mn = min(mn, filtMv); mx = max(mx, filtMv);
    }
  }
  Stats s;
  s.n = n;
  s.mean = sum / n;
  s.sd = sqrt(max(0.0, sum2 / n - (sum / n) * (sum / n)));
  s.minv = mn; s.maxv = mx;
  return s;
}

// ------------------------------------------------------------- calibration
// +1 if mV rises with force, -1 if it falls (magnet flipped), 0 if invalid.
int calDirection() {
  if (cal.n < 1) return 0;
  int dir = cal.dmv[0] > 0 ? 1 : -1;
  float prev = 0;
  for (int i = 0; i < cal.n; i++) {
    float x = cal.dmv[i] * dir;
    if (x <= prev) return 0;  // not monotonic: refuse to convert
    prev = x;
  }
  return dir;
}

// Piecewise-linear lookup. Sets *over when beyond the largest calibrated load:
// the reading is then not trusted (and may be at the mechanical stop).
float forceFromDelta(float d, bool *over) {
  *over = false;
  int dir = calDirection();
  if (dir == 0) return NAN;
  float x = d * dir, px = 0, pg = 0;
  for (int i = 0; i < cal.n; i++) {
    float xi = cal.dmv[i] * dir, gi = cal.gf[i];
    if (x <= xi) return pg + (x - px) * (gi - pg) / (xi - px);
    px = xi; pg = gi;
  }
  *over = true;
  return pg;
}

void addPoint(float gf, float dmv) {
  for (int i = 0; i < cal.n; i++) {
    if (fabsf(cal.gf[i] - gf) < 0.001f) {
      cal.dmv[i] = (cal.dmv[i] * cal.count[i] + dmv) / (cal.count[i] + 1);
      cal.count[i]++;
      return;
    }
  }
  if (cal.n >= MAX_POINTS) { Serial.println("# table full"); return; }
  int i = cal.n++;
  while (i > 0 && cal.gf[i - 1] > gf) {  // keep sorted by gf
    cal.gf[i] = cal.gf[i - 1]; cal.dmv[i] = cal.dmv[i - 1]; cal.count[i] = cal.count[i - 1];
    i--;
  }
  cal.gf[i] = gf; cal.dmv[i] = dmv; cal.count[i] = 1;
}

void saveCal() {
  prefs.begin("solesense", false);
  prefs.putInt("n", cal.n);
  prefs.putBytes("dmv", cal.dmv, sizeof(cal.dmv));
  prefs.putBytes("gf", cal.gf, sizeof(cal.gf));
  prefs.putBytes("cnt", cal.count, sizeof(cal.count));
  prefs.end();
  Serial.printf("# saved %d points to flash\n", cal.n);
}

void loadCal() {
  prefs.begin("solesense", true);
  cal.n = constrain(prefs.getInt("n", 0), 0, MAX_POINTS);
  if (cal.n) {
    prefs.getBytes("dmv", cal.dmv, sizeof(cal.dmv));
    prefs.getBytes("gf", cal.gf, sizeof(cal.gf));
    prefs.getBytes("cnt", cal.count, sizeof(cal.count));
  }
  prefs.end();
}

void listCal() {
  int dir = calDirection();
  Serial.printf("# tare %.1f mV, %d points, %s\n", tareMv, cal.n,
                cal.n == 0 ? "uncalibrated" : dir == 0 ? "NOT MONOTONIC - fix before use"
                : dir > 0 ? "mV rises with force" : "mV falls with force");
  Serial.println("#   gf      dmV   samples");
  for (int i = 0; i < cal.n; i++)
    Serial.printf("# %6.2f  %+8.2f  %d\n", cal.gf[i], cal.dmv[i], cal.count[i]);
}

void doTare() {
  Stats s = averageFor(AVERAGE_MS, "TARE");
  tareMv = s.mean;
  Serial.printf("# tare %.2f mV (sd %.2f, p-p %.2f, %d samples)\n", s.mean, s.sd, s.maxv - s.minv, s.n);
}

// -------------------------------------------------------------- SD logging
void startLog() {
  if (!haveSd) { Serial.println("# no SD card"); return; }
  char name[20];
  for (int i = 1; i < 10000; i++) {
    snprintf(name, sizeof(name), "/ss_%04d.csv", i);
    if (!SD.exists(name)) break;
  }
  logFile = SD.open(name, FILE_WRITE);
  if (!logFile) { Serial.println("# could not open log file"); return; }
  logFile.printf("# tare_mV=%.2f cal_points=%d\n", tareMv, cal.n);
  for (int i = 0; i < cal.n; i++) logFile.printf("# cal gf=%.3f dmV=%.3f n=%d\n", cal.gf[i], cal.dmv[i], cal.count[i]);
  logFile.println("ms,hall_mV,delta_mV,gf,flag");
  logging = true;
  Serial.printf("# logging to %s\n", name);
}

void stopLog() {
  if (logging) { logFile.close(); logging = false; Serial.println("# log closed"); }
}

// ----------------------------------------------------------------- display
void drawMessage(const char *big, const char *small) {
  if (!haveOled) return;
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(2); oled.setCursor(0, 20); oled.print(big);
  oled.setTextSize(1); oled.setCursor(0, 48); oled.print(small);
  oled.display();
}

void drawReading(Head head, float dmv, float gf, bool over) {
  if (!haveOled) return;
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0); oled.print(headName(head));
  if (logging) { oled.setCursor(104, 0); oled.print("LOG"); }
  oled.setCursor(0, 8);
  oled.print(cal.n ? (calDirection() ? "" : "CAL INVALID") : "UNCALIBRATED");

  oled.setTextSize(3);
  oled.setCursor(0, 20);
  if (head != HEAD_PRESSURE) oled.print("--");
  else if (!isnan(gf)) { if (over) oled.print(">"); oled.print(gf, gf < 10 ? 1 : 0); }
  else oled.printf("%+.0f", dmv);
  oled.setTextSize(1);
  oled.setCursor(110, 34); oled.print(!isnan(gf) ? "gf" : "mV");

  oled.setCursor(0, 56);
  oled.printf("%.0fmV d%+.1f", filtMv, dmv);
  if (over) { oled.setCursor(98, 56); oled.print("OVER"); }
  oled.display();
}

// ---------------------------------------------------------------- commands
void printHelp() {
  Serial.println(
    "# SoleSense pressure head - commands\n"
    "#   t        tare (no load, hold still 2 s)\n"
    "#   p <gf>   add calibration point at the load now on the balance, e.g. p 10\n"
    "#   l        list calibration table      d  delete last-added gf point\n"
    "#   x        clear table                 w  save table to flash\n"
    "#   n        5 s noise test at current load\n"
    "#   s        status line                 r  toggle plotter stream\n"
    "#   g        toggle SD logging           h  this help\n"
    "# Button: short press = tare, hold 1 s = toggle SD logging.");
}

void printStatus() {
  float d = filtMv - tareMv;
  bool over;
  float gf = forceFromDelta(d, &over);
  Serial.printf("# head=%s hall=%.1f mV tare=%.1f delta=%+.2f mV gf=%.2f%s oled=%d sd=%d log=%d\n",
                headName(detectHead(filtMv)), filtMv, tareMv, d, gf, over ? " OVER" : "",
                haveOled, haveSd, logging);
  if (filtMv < ADC_GOOD_MIN_MV || filtMv > ADC_GOOD_MAX_MV)
    Serial.println("# WARNING: outside the ESP32 ADC's accurate window (150-2450 mV)");
}

void handleCommand(char *line) {
  while (*line == ' ') line++;
  char c = line[0];
  float arg = atof(line + 1);
  switch (c) {
    case 't': doTare(); break;
    case 'p': {
      if (arg <= 0) { Serial.println("# usage: p <gf>, gf > 0 (tare is the 0 point)"); break; }
      char label[16]; snprintf(label, sizeof(label), "%.1f gf", arg);
      Stats s = averageFor(AVERAGE_MS, label);
      float d = s.mean - tareMv;
      addPoint(arg, d);
      Serial.printf("# point %.2f gf -> %+.2f mV (sd %.2f). Type w to save.\n", arg, d, s.sd);
      if (cal.n > 0 && calDirection() == 0) Serial.println("# WARNING: table not monotonic; check for stop contact or drift");
      break;
    }
    case 'l': listCal(); break;
    case 'd': if (cal.n) { cal.n--; Serial.println("# removed highest-gf point"); } break;
    case 'x': cal.n = 0; Serial.println("# table cleared (w to save)"); break;
    case 'w': saveCal(); break;
    case 'n': {
      Stats s = averageFor(5000, "NOISE");
      bool o;
      float g1 = forceFromDelta(s.mean - tareMv, &o), g2 = forceFromDelta(s.mean - tareMv + s.sd, &o);
      Serial.printf("# noise: mean %.2f mV, sd %.3f mV, p-p %.2f mV over %d samples", s.mean, s.sd, s.maxv - s.minv, s.n);
      if (!isnan(g1)) Serial.printf(" = about %.2f gf sd", fabsf(g2 - g1));
      Serial.println();
      break;
    }
    case 's': printStatus(); break;
    case 'r': streaming = !streaming; break;
    case 'g': logging ? stopLog() : startLog(); break;
    case 'h': case '?': printHelp(); break;
    case 0: break;
    default: Serial.println("# unknown command, h for help");
  }
}

void pollSerial() {
  static char buf[32];
  static int len = 0;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') {
      if (len) { buf[len] = 0; handleCommand(buf); len = 0; }
    } else if (len < (int)sizeof(buf) - 1) {
      buf[len++] = ch;
    }
  }
}

void pollButton() {
  static bool wasDown = false;
  static uint32_t downAt = 0;
  static bool longDone = false;
  bool down = digitalRead(PIN_BUTTON) == LOW;
  uint32_t now = millis();
  if (down && !wasDown) { downAt = now; longDone = false; }
  if (down && !longDone && now - downAt > 1000) { longDone = true; logging ? stopLog() : startLog(); }
  if (!down && wasDown && !longDone && now - downAt > 30) doTare();
  wasDown = down;
}

// -------------------------------------------------------------------- main
void setup() {
  pinMode(PIN_MOTOR_GATE, OUTPUT);
  digitalWrite(PIN_MOTOR_GATE, LOW);  // keep the motor off while sensing
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_HALL, INPUT);
  analogReadResolution(12);           // default 11 dB attenuation: ~0.15-2.45 V usable

  Serial.begin(115200);
  delay(200);
  Serial.println("\n# SoleSense pressure-head firmware");

  Wire.begin(PIN_SDA, PIN_SCL);
  Wire.beginTransmission(0x3C);
  if (Wire.endTransmission() == 0 && oled.begin(SSD1306_SWITCHCAPVCC, 0x3C)) haveOled = true;
  Serial.printf("# OLED %s\n", haveOled ? "found" : "not found (continuing without it)");

  haveSd = SD.begin(PIN_SD_CS);
  Serial.printf("# microSD %s\n", haveSd ? "found" : "not found (continuing without it)");

  loadCal();
  drawMessage("SoleSense", "settling...");
  for (int i = 0; i < 100; i++) { updateFilter(); delay(SAMPLE_MS); }

  Head h = detectHead(filtMv);
  Serial.printf("# head: %s (%.0f mV)\n", headName(h), filtMv);
  doTare();  // boot tare: keep the tip unloaded at power-on
  listCal();
  printHelp();
}

void loop() {
  static uint32_t nextSample = 0, nextReport = 0, nextDisplay = 0;
  uint32_t now = millis();

  pollSerial();
  pollButton();

  if ((int32_t)(now - nextSample) >= 0) { nextSample = now + SAMPLE_MS; updateFilter(); }

  if ((int32_t)(now - nextReport) >= 0 || (int32_t)(now - nextDisplay) >= 0) {
    Head head = detectHead(filtMv);
    float d = filtMv - tareMv;
    bool over;
    float gf = forceFromDelta(d, &over);
    bool railed = filtMv < ADC_GOOD_MIN_MV || filtMv > ADC_GOOD_MAX_MV;

    if ((int32_t)(now - nextReport) >= 0) {
      nextReport = now + REPORT_MS;
      if (streaming) {
        if (isnan(gf)) Serial.printf("dmV:%.2f\n", d);
        else Serial.printf("dmV:%.2f,gf:%.2f\n", d, gf);
      }
      if (logging) {
        const char *flag = railed ? "ADC_RAIL" : over ? "OVER" : head != HEAD_PRESSURE ? "NO_HEAD" : "";
        logFile.printf("%lu,%.2f,%.2f,%.3f,%s\n", (unsigned long)now, filtMv, d, gf, flag);
        if (now - lastFlush > 1000) { logFile.flush(); lastFlush = now; }
      }
    }
    if ((int32_t)(now - nextDisplay) >= 0) {
      nextDisplay = now + DISPLAY_MS;
      drawReading(head, d, gf, over || railed);
    }
  }
}
