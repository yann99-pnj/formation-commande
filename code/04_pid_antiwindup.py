"""Leçon 14 : effet de la saturation sur un PI, avec et sans anti-windup."""
import numpy as np

K, TAU = 20.0, 0.2          # moteur : 20 rad/s par volt, 0,2 s
UMAX = 12.0                 # l'alimentation ne donne pas plus
KP, KI = 0.2, 1.0
DT = 0.001

def essai(anti_windup):
    w = integrale = 0.0
    trace = []
    for k in range(3000):
        t = k * DT
        consigne = 300.0 if t < 1.0 else 100.0   # 300 rad/s est impossible
        e = consigne - w
        demande = KP * e + integrale
        u = np.clip(demande, -UMAX, UMAX)
        bloque = anti_windup and u != demande and e * demande > 0
        if not bloque:
            integrale += KI * e * DT
        w += DT * (K * u - w) / TAU
        trace.append(w)
    y = np.array(trace)[1000:]
    dehors = np.where(np.abs(y - 100) > 5)[0]
    return y.min(), (dehors[-1] + 1) * DT

for nom, aw in (("sans anti-windup", False), ("avec anti-windup", True)):
    mini, duree = essai(aw)
    print(f"{nom} : retour à 100 rad/s en {duree:.2f} s, minimum {mini:.1f} rad/s")
