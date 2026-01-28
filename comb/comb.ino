#include "BluetoothSerial.h"
#include <WiFi.h>
#include <WiFiUdp.h>
#include "esp_bt.h"
#include "esp_bt_main.h"

// --- CONFIGURATION ---
const char* ssid = "Nothing";
const char* password = "sharan777";
unsigned int localPort = 1234;

// PIN DEFINITIONS
const int RELAY_1 = 13;
const int RELAY_2 = 12;
const int RELAY_3 = 14;
const int RELAY_4 = 27;
#define LED_PIN 2

#define RELAY_ON LOW    
#define RELAY_OFF HIGH 

// Objects
BluetoothSerial SerialBT;
WiFiUDP udp;
char packetBuffer[255];

void turnAllOff() {
  digitalWrite(RELAY_1, RELAY_OFF);
  digitalWrite(RELAY_2, RELAY_ON); // Keeping your specific inverted logic
  digitalWrite(RELAY_3, RELAY_ON);
  digitalWrite(RELAY_4, RELAY_OFF);
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  Serial.begin(115200);

  // 1. Initialize Pins
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  pinMode(RELAY_3, OUTPUT);
  pinMode(RELAY_4, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  turnAllOff();

  // 2. Start WiFi First (Easier to establish connection before BT starts)
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  int retry = 0;
  while (WiFi.status() != WL_CONNECTED && retry < 20) {
    delay(500);
    Serial.print(".");
    retry++;
  }
  
  if(WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
    udp.begin(localPort);
  } else {
    Serial.println("\nWiFi Failed - Continuing with BT only");
  }

  // 3. Enable WiFi/BT Coexistence
  esp_bt_controller_config_t bt_cfg = BT_CONTROLLER_INIT_CONFIG_DEFAULT();
  esp_bt_controller_init(&bt_cfg);

  // 4. Start Bluetooth
  // Note: If you can't see the device on your phone, 
  // temporarily comment out the WiFi lines to pair it first.
  if (!SerialBT.begin("ESP32_Voice_Control")) {
    Serial.println("Bluetooth Error!");
  } else {
    Serial.println("Bluetooth Ready to Pair!");
  }
}

void loop() {
  // --- PART 1: BLUETOOTH VOICE COMMANDS ---
  if (SerialBT.available()) {
    String command = SerialBT.readStringUntil('\n');
    command.trim();
    command.toLowerCase();
    Serial.print("BT Command: ");
    Serial.println(command);

    if (command == "turn on switch 1" || command == "turn on switch one") { digitalWrite(RELAY_1, RELAY_ON); }
    else if (command == "turn off switch 1" || command == "turn off switch one") { digitalWrite(RELAY_1, RELAY_OFF); }
    else if (command == "turn on switch 2" || command == "turn on switch two" || command == "turn on switch to") { digitalWrite(RELAY_2, RELAY_OFF); }
    else if (command == "turn off switch 2" || command == "turn off switch two" || command == "turn off switch to") { digitalWrite(RELAY_2, RELAY_ON); }
    else if (command == "turn on switch 3" || command == "turn on switch three") { digitalWrite(RELAY_3, RELAY_OFF); }
    else if (command == "turn off switch 3" || command == "turn off switch three") { digitalWrite(RELAY_3, RELAY_ON); }
    else if (command == "turn on switch 4" || command == "turn on switch four") { digitalWrite(RELAY_4, RELAY_ON); }
    else if (command == "turn off switch 4" || command == "turn off switch four") { digitalWrite(RELAY_4, RELAY_OFF); }
  }

  // --- PART 2: WIFI UDP COMMANDS (Python Gestures) ---
  int packetSize = udp.parsePacket();
  if (packetSize) {
    // BLINK LED TO SHOW PACKET ARRIVED
    digitalWrite(LED_PIN, HIGH); 
    
    int len = udp.read(packetBuffer, 255);
    if (len > 0) {
      packetBuffer[len] = 0; // Null terminate string
      char gesture = packetBuffer[0];
      
      Serial.print("RAW DATA RECEIVED: ");
      Serial.println(gesture);

      switch (gesture) {
        case '1': digitalWrite(RELAY_1, RELAY_ON); break;
        case '5': digitalWrite(RELAY_1, RELAY_OFF); break;
        case '2': digitalWrite(RELAY_2, RELAY_OFF); break;
        case '6': digitalWrite(RELAY_2, RELAY_ON); break;
        case '3': digitalWrite(RELAY_3, RELAY_OFF); break;
        case '7': digitalWrite(RELAY_3, RELAY_ON); break;
        case '4': digitalWrite(RELAY_4, RELAY_ON); break;
        case '8': digitalWrite(RELAY_4, RELAY_OFF); break;
        case '0': digitalWrite(LED_PIN, HIGH); break;
      }
    }
    delay(10);
    digitalWrite(LED_PIN, LOW);
  }
  delay(10); 
}