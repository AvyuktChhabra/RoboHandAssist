// Arduino code for Servo control via Serial
#include <Servo.h>

Servo myServo;
const int SERVO_PIN = 9;  // Connect servo to pin 9

// Servo positions
const int POS_NO_OBJECT = 0;    // Position when no object detected
const int POS_OBJECT = 180;      // Position when object detected

void setup() {
  Serial.begin(9600);
  myServo.attach(SERVO_PIN);
  myServo.write(POS_NO_OBJECT);  // Initial position
  
  // Send ready signal
  Serial.println("Arduino Ready - Servo Initialized");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    
    if (command == '1') {
      // Object detected - Move servo to detection position
      myServo.write(POS_OBJECT);
      Serial.println("Servo moved to detection position");
    } 
    else if (command == '0') {
      // No object - Return servo to initial position
      myServo.write(POS_NO_OBJECT);
      Serial.println("Servo returned to initial position");
    }
  }
}