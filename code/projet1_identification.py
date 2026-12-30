"""Projet 1, étape 2 : trouver K et tau à partir de l'essai, puis calculer le PI.

Usage : python projet1_identification.py mesures.csv
Sans fichier, le programme fabrique un essai simulé pour s'entraîner.
"""
import sys
import numpy as np
from scipy.optimize import curve_fit

T0, U0 = 0.2, 6.0           # instant et hauteur de l'échelon

def modele(t, K, tau):
    return np.where(t < T0, 0.0, K * U0 * (1 - np.exp(-(t - T0) / tau)))

if len(sys.argv) > 1:
    d = np.genfromtxt(sys.argv[1], delimiter=",", names=True)
    t, w = d["t"], d["w"]
else:
    print("(essai simulé : K réel = 20, tau réel = 0.2)")
    t = np.arange(0, 2.0, 0.02)
    pas = 2 * np.pi / 44 / 0.02                      # résolution du codeur
    bruit = np.random.default_rng(0).normal(0, 2, t.size)
    w = np.round((modele(t, 20, 0.2) + bruit) / pas) * pas

montee = t < 2.0
(K, tau), _ = curve_fit(modele, t[montee], w[montee], p0=(10, 0.1))
residu = np.std(w[montee] - modele(t[montee], K, tau))
print(f"K = {K:.2f} rad/s/V   tau = {tau:.3f} s   écart type = {residu:.1f} rad/s")

tau_bf = 0.1                                         # rapidité voulue
Kp = tau / (K * tau_bf)
print(f"PI : Kp = {Kp:.3f} V/(rad/s)   Ki = {Kp / tau:.3f} V/rad")
