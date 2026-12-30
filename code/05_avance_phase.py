"""Leçon 15 : correcteur à avance de phase sur la position du moteur."""
import numpy as np
import control as ct

G = ct.tf([100], [1, 5, 0])
Kp = 1.0
_, pm0, _, wc0 = ct.margin(Kp * G)

ajout = np.radians(35)                                  # avance demandée
a = (1 + np.sin(ajout)) / (1 - np.sin(ajout))
w = np.logspace(0, 3, 20000)
gain = np.abs((Kp * G)(1j * w))
wm = w[np.argmin(np.abs(gain - 1 / np.sqrt(a)))]        # future pulsation de coupure
T = 1 / (wm * np.sqrt(a))
C = Kp * ct.tf([a * T, 1], [T, 1])
_, pm1, _, wc1 = ct.margin(C * G)

print(f"a={a:.2f}  T={T:.4f} s  wm={wm:.1f} rad/s")
for nom, sys, pm, wc in (("sans", Kp * G, pm0, wc0), ("avec", C * G, pm1, wc1)):
    s = ct.step_info(ct.feedback(sys, 1), SettlingTimeThreshold=0.05)
    print(f"{nom} avance : marge de phase={pm:.1f} deg à {wc:.1f} rad/s, "
          f"D={s['Overshoot']:.1f} %, t5%={s['SettlingTime']:.2f} s")
