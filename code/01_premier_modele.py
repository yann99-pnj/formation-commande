"""Leçon 2 : simuler le moteur sans boîte noire, avec la méthode d'Euler."""
R = 2.0       # résistance de l'induit (ohm)
K = 0.05      # constante de couple (N.m/A) et de fem (V.s/rad)
J = 2.5e-4    # inertie du rotor et de la charge (kg.m2)

U = 12.0      # tension appliquée (V)
dt = 0.001    # pas de calcul (s)
w = 0.0       # vitesse au départ (rad/s)

for k in range(1001):
    t = k * dt
    if k % 200 == 0:
        print(f"t = {t:.1f} s   vitesse = {w:6.1f} rad/s")
    i = (U - K * w) / R      # loi des mailles
    dw = K * i / J           # principe fondamental de la dynamique
    w = w + dw * dt          # on avance d'un petit pas
