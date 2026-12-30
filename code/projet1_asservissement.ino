// Projet 1, étape 3 : asservissement de vitesse PI avec anti-windup.
// Même câblage que projet1_mesure.ino.
const byte CODEUR_A = 2, CODEUR_B = 3;
const byte IN1 = 7, IN2 = 8, ENA = 9;
const float IMPULSIONS = 44.0;                // à adapter à ton codeur
const float V_MAX = 10.0;                     // à mesurer
const unsigned long TE_MS = 20;
const float TE = TE_MS / 1000.0;

// Réglage calculé à partir de K = 20 rad/s/V et tau = 0,2 s (tau en boucle fermée : 0,1 s)
const float KP = 0.1;                         // V par rad/s
const float KI = 0.5;                         // V par rad
const float ALPHA = 0.5;                      // filtre de la mesure

volatile long compteur = 0;
float consigne = 0, integrale = 0, wf = 0;

void lireCodeurA() { compteur += (digitalRead(CODEUR_A) == digitalRead(CODEUR_B)) ? -1 : 1; }
void lireCodeurB() { compteur += (digitalRead(CODEUR_A) == digitalRead(CODEUR_B)) ? 1 : -1; }

void appliquer(float volts) {
  digitalWrite(IN1, volts >= 0 ? HIGH : LOW);
  digitalWrite(IN2, volts >= 0 ? LOW : HIGH);
  analogWrite(ENA, (int)(fabs(volts) / V_MAX * 255));
}

float correcteurPI(float e) {
  float candidate = integrale + KI * e * TE;
  float demande = KP * e + candidate;
  float u = constrain(demande, -V_MAX, V_MAX);
  if (u == demande || e * demande < 0) integrale = candidate;   // anti-windup
  return u;
}

void setup() {
  Serial.begin(115200);
  pinMode(CODEUR_A, INPUT_PULLUP);
  pinMode(CODEUR_B, INPUT_PULLUP);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(CODEUR_A), lireCodeurA, CHANGE);
  attachInterrupt(digitalPinToInterrupt(CODEUR_B), lireCodeurB, CHANGE);
}

void loop() {
  if (Serial.available()) {                   // envoie par exemple 100 puis Entrée
    float v = Serial.parseFloat();
    if (Serial.read() == '\n') consigne = constrain(v, -180, 180);
  }
  static unsigned long suivant = millis();
  static long ancien = 0;
  if ((long)(millis() - suivant) < 0) return;
  suivant += TE_MS;

  noInterrupts(); long n = compteur; interrupts();
  float w = (n - ancien) * TWO_PI / IMPULSIONS / TE;
  ancien = n;
  wf += ALPHA * (w - wf);

  float u = correcteurPI(consigne - wf);
  appliquer(u);
  Serial.print(consigne); Serial.print(' ');  // courbes dans le Traceur série
  Serial.print(wf); Serial.print(' ');
  Serial.println(u * 10);
}
