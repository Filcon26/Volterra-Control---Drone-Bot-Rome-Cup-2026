int pinAvanti = 2;
int pinDietro = 3;
int pinDestra = 4;
int pinSinistra = 5;
int tempoMovimento = 200; //millisecondi del movimento
int angle = 0;

void setup() {
  Serial.begin(9600);
  pinMode(pinAvanti, OUTPUT);
  pinMode(pinDietro, OUTPUT);
  pinMode(pinSinistra, OUTPUT);
  pinMode(pinDestra, OUTPUT);
  stopAll();
}

void loop() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');
    angle = input.toInt();

    straightenWheels();

    if (angle >= 75 && angle <= 105) {
      moveForward(tempoMovimento);

    } else if (angle <= -75 && angle >= -105) {
      moveBackward(tempoMovimento);

    } else if ((angle >= -15 && angle <= 15)) {
      turnRight();
      moveForward(tempoMovimento);

    } else if ((angle >= 165 || angle <= -165)) {
      turnLeft();
      moveForward(tempoMovimento);

    } else if (angle > 15 && angle < 75) {
      turnLeft();
      int t = map(angle, 15, 75, 300, 700);
      moveForward(t);

    } else if (angle > 105 && angle < 165) {
      turnLeft();
      int t = map(angle, 105, 165, 700, 1000);
      moveForward(t);

    } else if (angle < -15 && angle > -75) {
      turnRight();
      int t = map(-angle, 15, 75, 300, 700);
      moveForward(t);

    } else if (angle < -105 && angle > -165) {
      turnRight();
      int t = map(-angle, 105, 165, 700, 1000);
      moveForward(t);
    }

    stopAll();          // Ferma tutto
    //delay(1000);        // Aspetta 1 secondo prima di accettare un nuovo comando
  }
}

void moveForward(int duration_ms) {
  digitalWrite(pinAvanti, HIGH);
  delay(duration_ms);
  digitalWrite(pinAvanti, LOW);
}

void moveBackward(int duration_ms) {
  digitalWrite(pinDietro, HIGH);
  delay(duration_ms);
  digitalWrite(pinDietro, LOW);
}

void turnLeft() {
  digitalWrite(pinSinistra, HIGH);
  digitalWrite(pinDestra, LOW);
  delay(50);
}

void turnRight() {
  digitalWrite(pinDestra, HIGH);
  digitalWrite(pinSinistra, LOW);
  delay(50);
}

void straightenWheels() {
  digitalWrite(pinSinistra, LOW);
  digitalWrite(pinDestra, LOW);
}

void stopAll() {
  digitalWrite(pinAvanti, LOW);
  digitalWrite(pinDietro, LOW);
  straightenWheels();
}
