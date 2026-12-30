"""Leçons 4 à 6 : fonctions de transfert, bouclage et réponse indicielle."""
import control as ct

G = ct.tf([100], [1, 5, 0])          # position du moteur : 100 / (s(s+5))

for Kp in (0.0625, 0.25, 1.0):
    F = ct.feedback(Kp * G, 1)       # boucle fermée à retour unitaire
    wn, xi, poles = ct.damp(F, doprint=False)
    s = ct.step_info(F, SettlingTimeThreshold=0.05)
    print(f"Kp={Kp:<6}  wn={wn[0]:5.2f}  xi={xi[0]:.2f}  "
          f"D={s['Overshoot']:5.1f} %  t5%={s['SettlingTime']:.2f} s")
