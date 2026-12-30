"""Projet 3 : robot mobile à deux roues qui rejoint puis suit une ligne droite."""
import numpy as np

V = 0.3                      # vitesse d'avance (m/s)
WN, XI = 2.0, 1.0            # dynamique voulue
K1, K2 = WN**2 / V, 2 * XI * WN
WMAX = 2.0                   # vitesse de rotation maximale (rad/s)
TAU = 0.1                    # retard de la boucle de vitesse des roues (s)
RAYON, VOIE = 0.033, 0.16    # roue et écartement (m)
DT = 0.02                    # 50 Hz

def simuler(ecart0, duree=8.0, bruit=0.0, graine=1):
    rng = np.random.default_rng(graine)
    y, psi, w = ecart0, 0.0, 0.0
    ys = []
    for _ in range(int(duree / DT)):
        mesure = y + rng.normal(0, bruit)
        psi_ref = np.clip(-K1 / K2 * mesure, -1.0, 1.0)     # boucle externe : cap désiré
        w_ref = np.clip(K2 * (psi_ref - psi), -WMAX, WMAX)  # boucle interne : rotation
        w += DT * (w_ref - w) / TAU
        psi += DT * w
        y += DT * V * np.sin(psi)
        ys.append(y)
    ys = np.array(ys)
    dehors = np.where(np.abs(ys) > 0.05 * abs(ecart0))[0]
    droite, gauche = (V + w * VOIE / 2) / RAYON, (V - w * VOIE / 2) / RAYON
    return (dehors[-1] + 1) * DT, -min(ys.min(), 0), np.std(ys[-100:]), droite, gauche

if __name__ == "__main__":
    print(f"K1 = {K1:.2f}   K2 = {K2:.2f}")
    for y0, b in ((0.1, 0.0), (0.5, 0.0), (0.5, 0.01)):
        t, dep, sig, d, g = simuler(y0, bruit=b)
        print(f"écart {y0} m, bruit {b*1000:.0f} mm : t5%={t:.2f} s, "
              f"dépassement {dep*1000:.1f} mm, dispersion finale {sig*1000:.2f} mm")
    print(f"roues en ligne droite : {V / RAYON:.2f} rad/s chacune")
