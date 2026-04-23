// ============================================================
//  ESP32 IoT Home Controller - UDP Listener (DEBUG VERSION)
// ============================================================

#include <WiFi.h>
#include <WiFiUdp.h>

// ──────────────────────────────────────────────────────────
//  WiFi Credentials
// ──────────────────────────────────────────────────────────
const char* WIFI_SSID     = "Rupesh";
const char* WIFI_PASSWORD = "rupeshpika1234567";

// ──────────────────────────────────────────────────────────
//  GPIO Pins
// ──────────────────────────────────────────────────────────
#define PIN_LIGHT   18
#define PIN_FAN     19
#define PIN_TV      21
#define PIN_HEATER  20

// UDP
#define UDP_PORT 12345
WiFiUDP udp;
char packetBuffer[64];

void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println("\n=============================");
  Serial.println("  ESP32 IoT Controller Boot");
  Serial.println("=============================");

  // Setup pins
  pinMode(PIN_LIGHT,  OUTPUT);
  pinMode(PIN_FAN,    OUTPUT);
  pinMode(PIN_TV,     OUTPUT);
  pinMode(PIN_HEATER, OUTPUT);

  digitalWrite(PIN_LIGHT,  LOW);
  digitalWrite(PIN_FAN,    LOW);
  digitalWrite(PIN_TV,     LOW);
  digitalWrite(PIN_HEATER, LOW);

  Serial.println("[GPIO] All devices OFF");

  // Connect WiFi
  Serial.printf("[WiFi] Connecting to: %s\n", WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    attempts++;
    if (attempts > 30) {
      Serial.println("\n[WiFi] FAILED! Restart ESP32.");
      while (true);
    }
  }

  Serial.println("\n[WiFi] Connected!");
  Serial.print("[WiFi] IP Address: ");
  Serial.println(WiFi.localIP());

  Serial.printf("[UDP] Listening on port %d\n", UDP_PORT);
  Serial.println("=============================");
  Serial.println("  Ready for commands!");
  Serial.println("=============================\n");

  udp.begin(UDP_PORT);
}

void loop() {
  int packetSize = udp.parsePacket();

  if (packetSize > 0) {

    // ── Sender info ─────────────────────
    IPAddress remoteIP = udp.remoteIP();
    int remotePort = udp.remotePort();

    Serial.println("\n========== PACKET RECEIVED ==========");
    Serial.print("[FROM] ");
    Serial.print(remoteIP);
    Serial.print(":");
    Serial.println(remotePort);

    // ── Read data ──────────────────────
    int len = udp.read(packetBuffer, sizeof(packetBuffer) - 1);
    if (len > 0) packetBuffer[len] = '\0';

    Serial.print("[RAW DATA] ");
    Serial.println(packetBuffer);

    String cmd = String(packetBuffer);
    cmd.trim();

    Serial.print("[PARSED CMD] ");
    Serial.println(cmd);

    // ───────────────────────────────────
    //  DEVICE CONTROL
    // ───────────────────────────────────

    // LIGHT
    if (cmd == "light_on") {
      digitalWrite(PIN_LIGHT, HIGH);
      Serial.println("[ACT] LIGHT → ON");
    }
    else if (cmd == "light_off") {
      digitalWrite(PIN_LIGHT, LOW);
      Serial.println("[ACT] LIGHT → OFF");
    }

    // FAN
    else if (cmd == "fan_on") {
      digitalWrite(PIN_FAN, HIGH);
      Serial.println("[ACT] FAN → ON");
    }
    else if (cmd == "fan_off") {
      digitalWrite(PIN_FAN, LOW);
      Serial.println("[ACT] FAN → OFF");
    }

    // TV
    else if (cmd == "tv_on") {
      digitalWrite(PIN_TV, HIGH);
      Serial.println("[ACT] TV → ON");
    }
    else if (cmd == "tv_off") {
      digitalWrite(PIN_TV, LOW);
      Serial.println("[ACT] TV → OFF");
    }

    // HEATER
    else if (cmd == "heater_on") {
      digitalWrite(PIN_HEATER, HIGH);
      Serial.println("[ACT] HEATER → ON");
    }
    else if (cmd == "heater_off") {
      digitalWrite(PIN_HEATER, LOW);
      Serial.println("[ACT] HEATER → OFF");
    }

    // UNKNOWN COMMAND
    else {
      Serial.print("[WARN] Unknown command: ");
      Serial.println(cmd);
    }

    Serial.println("====================================\n");
  }
}