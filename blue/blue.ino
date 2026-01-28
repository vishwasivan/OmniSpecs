#include "BluetoothSerial.h"

BluetoothSerial SerialBT;
#include <Arduino.h>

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
}

void setup() {
  Serial.begin(115200);
  // This is the name your phone will see
  SerialBT.begin("ESP32_Voice_Control"); 
  Serial.println("The device is started, now you can pair it with bluetooth!");
  Serial.begin(9600);
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  pinMode(RELAY_3, OUTPUT);
  pinMode(RELAY_4, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  turnAllOff();
}

void loop() {
  if (SerialBT.available()) {
    String command = SerialBT.readStringUntil('\n'); // Read the text
    command.trim(); // Remove extra spaces or newlines
    
    Serial.print("Received: ");
    Serial.println(command);

    // Simple Logic
    if (gesture == "turn on switch 1") {
      Serial.println("Mode: Relay 1 Active");
      digitalWrite(RELAY_1, RELAY_ON);
    }
    else if (command == "turn on switch 2") {
      Serial.println("Mode: Relay 2 Active");
      digitalWrite(RELAY_2, RELAY_OFF);
    }
    else if (command == "turn on switch 3") {
      Serial.println("Mode: Relay 3 Active");
      digitalWrite(RELAY_3, RELAY_ON);
    }
    else if (command == "turn on switch 4") {
      Serial.println("Mode: Relay 4 Active");
      digitalWrite(RELAY_4, RELAY_ON);
    }
    else if (command == "turn off switch 1") {
      Serial.println("Mode: Relay 1 Deactive");
      digitalWrite(RELAY_1, RELAY_OFF);
    }
    else if (command == "turn off switch 2") {
      Serial.println("Mode: Relay 2 Deactive");
      digitalWrite(RELAY_2, RELAY_ON);
    }
    else if (command == "turn off switch 3") {
      Serial.println("Mode: Relay 3 Deactive");
      digitalWrite(RELAY_3, RELAY_OFF);
    }
    else if (command == "turn off switch 4") {
      Serial.println("Mode: Relay 4 Deactive");
      digitalWrite(RELAY_4, RELAY_OFF);
    }
  }
  delay(20);
  if (Serial.available() > 0) {
    char gesture = Serial.read();
    if (gesture == '1') {
      Serial.println("Mode: Relay 1 Active");
      digitalWrite(RELAY_1, RELAY_ON);
    }
    else if (gesture == '2') {
      Serial.println("Mode: Relay 2 Active");
      digitalWrite(RELAY_2, RELAY_OFF);
    }
    else if (gesture == '3') {
      Serial.println("Mode: Relay 3 Active");
      digitalWrite(RELAY_3, RELAY_ON);
    }
    else if (gesture == '4') {
      Serial.println("Mode: Relay 4 Active");
      digitalWrite(RELAY_4, RELAY_ON);
    }
    else if (gesture == '5') {
      Serial.println("Mode: Relay 1 Deactive");
      digitalWrite(RELAY_1, RELAY_OFF);
    }
    else if (gesture == '6') {
      Serial.println("Mode: Relay 2 Deactive");
      digitalWrite(RELAY_2, RELAY_ON);
    }
    else if (gesture == '7') {
      Serial.println("Mode: Relay 3 Deactive");
      digitalWrite(RELAY_3, RELAY_OFF);
    }
    else if (gesture == '8') {
      Serial.println("Mode: Relay 4 Deactive");
      digitalWrite(RELAY_4, RELAY_OFF);
    }
    else if (gesture == '0') {
      digitalWrite(LED_PIN, HIGH);
    }
  }
}