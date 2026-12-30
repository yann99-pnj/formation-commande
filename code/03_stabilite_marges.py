"""Leçons 7, 9, 10 et 11 : stabilité et marges de K / (s(s+2)(s+5))."""
import numpy as np
import control as ct

for K in (4.06, 10, 20, 70, 100):
    L = ct.tf([K], [1, 7, 10, 0])
    p = ct.poles(ct.feedback(L, 1))
    gm, pm, w180, wc = ct.margin(L)
    dominant = p[np.argmax(p.real)]
    print(f"K={K:<5} pôle dominant={dominant.real:+.2f}{dominant.imag:+.2f}j  "
          f"marge de gain={20*np.log10(gm):+6.1f} dB  marge de phase={pm:+6.1f} deg")
