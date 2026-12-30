"""Leçon 16 : modèle échantillonné du moteur et limite de stabilité."""
import numpy as np
import control as ct

G = ct.tf([20], [0.2, 1])
for Te in (0.005, 0.02, 0.1):
    Gd = ct.sample_system(G, Te, "zoh")
    b = Gd.num[0][0][-1]
    a = -Gd.den[0][0][-1]
    kmax = (1 + a) / b                     # le pôle a - b.Kp doit rester > -1
    print(f"Te={Te*1000:5.0f} ms   w[k+1] = {a:.4f} w[k] + {b:.4f} u[k]   Kp max = {kmax:.2f}")
