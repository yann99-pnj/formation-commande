"""Projet 2 : pendule inversé sur chariot, stabilisé par LQR sur le modèle non linéaire."""
import numpy as np
import control as ct

M, m, l, g = 0.5, 0.2, 0.3, 9.81            # chariot, masse, longueur, gravité
FMAX, COURSE = 10.0, 0.5                    # force (N) et demi-longueur du rail (m)

# Modèle linéaire autour de la verticale haute. État : [x, vx, theta, vtheta]
A = np.array([[0, 1, 0, 0],
              [0, 0, -m * g / M, 0],
              [0, 0, 0, 1],
              [0, 0, (M + m) * g / (M * l), 0]])
B = np.array([[0], [1 / M], [0], [-1 / (M * l)]])
Q = np.diag([10.0, 1.0, 10.0, 1.0])
K, _, poles = ct.lqr(A, B, Q, [[0.1]])

def derivee(z, F):
    """Équations complètes, sans approximation des petits angles."""
    _, vx, th, om = z
    s, c = np.sin(th), np.cos(th)
    ax = (F + m * l * om**2 * s - m * g * s * c) / (M + m * s**2)
    return np.array([vx, ax, om, (g * s - ax * c) / l])

def simuler(theta0_deg, dt=0.002, duree=5.0):
    z = np.array([0.0, 0.0, np.radians(theta0_deg), 0.0])
    xmax = fmax = 0.0
    for _ in range(int(duree / dt)):
        F = float(np.clip((-K @ z)[0], -FMAX, FMAX))
        k1 = derivee(z, F)                  # Runge-Kutta d'ordre 4
        k2 = derivee(z + dt / 2 * k1, F)
        k3 = derivee(z + dt / 2 * k2, F)
        k4 = derivee(z + dt * k3, F)
        z = z + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        xmax, fmax = max(xmax, abs(z[0])), max(fmax, abs(F))
        if abs(z[2]) > np.pi / 2:
            return "tombe", xmax, fmax
        if abs(z[0]) > COURSE:
            return "sort du rail", xmax, fmax
    return "stable", xmax, fmax

if __name__ == "__main__":
    print("K =", np.round(K, 2))
    print("pôles =", np.round(poles, 2))
    for angle in (5, 10, 20, 30, 40):
        etat, x, f = simuler(angle)
        print(f"départ {angle:2d} deg : {etat:12s} chariot {x:.2f} m, force max {f:.1f} N")
