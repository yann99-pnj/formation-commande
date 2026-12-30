"""Leçons 17 à 19 : retour d'état, observateur et LQR sur la position du moteur."""
import numpy as np
import control as ct

A = np.array([[0.0, 1.0], [0.0, -5.0]])     # état : [position, vitesse]
B = np.array([[0.0], [100.0]])
C = np.array([[1.0, 0.0]])                  # on ne mesure que la position

print("rang commandabilité :", np.linalg.matrix_rank(ct.ctrb(A, B)))
print("rang observabilité  :", np.linalg.matrix_rank(ct.obsv(A, C)))

Kc = ct.place(A, B, [-8 + 8j, -8 - 8j])
print("K (placement)  =", np.round(Kc, 4))

Lo = ct.place(A.T, C.T, [-40, -50]).T
print("L (observateur) =", np.round(Lo.ravel(), 1))

for q in (1, 100):
    Kq, _, p = ct.lqr(A, B, np.diag([q, 0.0]), [[1.0]])
    print(f"LQR q={q:<4} K={np.round(Kq, 3)}  pôles={np.round(p, 1)}")
