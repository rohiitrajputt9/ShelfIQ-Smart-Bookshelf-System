#include <WiFi.h>
#include <WebServer.h>

WebServer server(80);

#define IR_C1 27

bool c1Occupied;

void readSlot() {
  c1Occupied = (digitalRead(IR_C1) == LOW);  
}

void handleStatus() {
  readSlot();
  String json = "{\"C1\":" + String(c1Occupied ? 1 : 0) + "}";
  server.send(200, "application/json", json);
}

void setup() {
  Serial.begin(115200);
  pinMode(IR_C1, INPUT);

  WiFi.begin("snehal", "123456789");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nESP32 Connected");
  Serial.println(WiFi.localIP());

  server.on("/status", handleStatus);
  server.begin();
}

void loop() {
  server.handleClient();
}
