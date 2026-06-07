// Road Damage Detection - Ultrasonic Sensor Interface
// Hardware: Arduino Uno + HC-SR04 Ultrasonic Sensor
// Sends distance measurement (cm) over Serial to the Python application

const int TRIG_PIN = 9;
const int ECHO_PIN = 10;
const unsigned long MEASURE_INTERVAL = 100;  // ms between readings

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);
}

void loop() {
  float distance = measureDistance();
  
  if (distance >= 0) {
    Serial.println(distance, 1);  // Send as "12.3" over serial
  }
  
  delay(MEASURE_INTERVAL);
}

float measureDistance() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long duration = pulseIn(ECHO_PIN, HIGH, 30000);  // timeout at ~5m
  
  if (duration == 0) {
    return -1.0;  // No echo received
  }

  // Speed of sound: 343 m/s = 0.0343 cm/us
  // Distance = (duration * 0.0343) / 2
  float distance = (duration * 0.0343) / 2.0;
  
  return distance;
}
