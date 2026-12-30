// Projet 1, étape 1 : envoyer un échelon de tension et enregistrer la vitesse.
// Uno R3 + pont en H L298N + moteur 12 V avec codeur en quadrature.
const byte CODEUR_A = 2, CODEUR_B = 3;        // broches d'interruption
const byte IN1 = 7, IN2 = 8, ENA = 9;         // ENA doit être une broche PWM
const float IMPULSIONS = 44.0;                // fronts par tour (11 x 4) : à adapter
const float V_MAX = 10.0;                     // tension aux bornes du moteur à PWM 255 : à mesurer
const unsigned long TE = 20;                  // période en ms

volatile long compteur = 0;

void lireCodeurA() { compteur += (digitalRead(CODEUR_A) == digitalRead(CODEUR_B)) ? -1 : 1; }
void lireCodeurB() { compteur += (digitalRead(CODEUR_A) == digitalRead(CODEUR_B)) ? 1 : -1; }

void appliquer(float volts) {
  volts = constrain(volts, -V_MAX, V_MAX);
  digitalWrite(IN1, volts >= 0 ? HIGH : LOW);
  digitalWrite(IN2, volts >= 0 ? LOW : HIGH);
  analogWrite(ENA, (int)(fabs(volts) / V_MAX * 255));
}

void setup() {
  Serial.begin(115200);
  pinMode(CODEUR_A, INPUT_PULLUP);
  pinMode(CODEUR_B, INPUT_PULLUP);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(CODEUR_A), lireCodeurA, CHANGE);
  attachInterrupt(digitalPinToInterrupt(CODEUR_B), lireCodeurB, CHANGE);
  appliquer(0);
  delay(1000);
  Serial.println("t,u,w");
}

void loop() {
  static unsigned long debut = millis(), suivant = debut;
  static long ancien = 0;
  if ((long)(millis() - suivant) < 0) return;
  suivant += TE;

  noInterrupts(); long n = compteur; interrupts();      // copie sans être interrompu
  float w = (n - ancien) * TWO_PI / IMPULSIONS / (TE / 1000.0);
  ancien = n;

  float t = (millis() - debut) / 1000.0;
  float u = (t >= 0.2 && t < 2.0) ? 6.0 : 0.0;          // échelon de 6 V
  appliquer(u);
  if (t < 2.5) {
    Serial.print(t, 3); Serial.print(','); Serial.print(u, 1); Serial.print(','); Serial.println(w, 1);
  }
}
