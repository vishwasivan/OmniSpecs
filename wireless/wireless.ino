#include <WiFi.h>
#include <WiFiUdp.h>

// --- WIFI CONFIGURATION ---
const char* ssid = "AndroidAP3685";
const char* password = "Vishwa123";

// UDP Configuration
WiFiUDP udp;
unsigned int localPort = 1234;
char packetBuffer[255]; 

// PIN DEFINITIONS
const int RELAY_1 = 13;
const int RELAY_2 = 12;
const int RELAY_3 = 14;
const int RELAY_4 = 27;
#define LED_PIN 2

#define RELAY_ON LOW   
#define RELAY_OFF HIGH 

void turnAllOff() {
  digitalWrite(RELAY_1, RELAY_OFF);
  digitalWrite(RELAY_2, RELAY_ON);
  digitalWrite(RELAY_3, RELAY_OFF);
  digitalWrite(RELAY_4, RELAY_OFF);
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  Serial.begin(115200);
  
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  pinMode(RELAY_3, OUTPUT);
  pinMode(RELAY_4, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  turnAllOff();

  // Connect to Wi-Fi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\nConnected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP()); // Use this IP in your Python script

  udp.begin(localPort);
}

void loop() {
  int packetSize = udp.parsePacket();
  if (packetSize) {
    int len = udp.read(packetBuffer, 255);
    if (len > 0) {
      char gesture = packetBuffer[0];
      
      switch (gesture) {
        case '1': digitalWrite(RELAY_1, RELAY_ON); break;
        case '5': digitalWrite(RELAY_1, RELAY_OFF); break;
        case '2': digitalWrite(RELAY_2, RELAY_OFF); break;
        case '6': digitalWrite(RELAY_2, RELAY_ON); break;
        case '3': digitalWrite(RELAY_3, RELAY_ON); break;
        case '7': digitalWrite(RELAY_3, RELAY_OFF); break;
        case '4': digitalWrite(RELAY_4, RELAY_ON); break;
        case '8': digitalWrite(RELAY_4, RELAY_OFF); break;
        case '0': 
          digitalWrite(LED_PIN, HIGH); 
          break;
      }
      Serial.print("Received Command: ");
      Serial.println(gesture);
    }
  }
}