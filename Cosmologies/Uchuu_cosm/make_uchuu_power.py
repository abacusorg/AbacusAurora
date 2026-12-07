#!/usr/bin/env python3
"""Make Uchuu_power_z0 (the spectrum Abacus reads for the Uchuu-matched box) the way Uchuu's 2LPTic built its spectrum.

    cd Cosmologies/Uchuu_cosm && python make_uchuu_power.py

param_uchuu2000_planck2016 sets WhichSpectrum 0, WhichTransfer 2, FileWithInputTransfer camb_planck2016_tf_z0.dat, PrimordialIndex 0.9667
and Sigma8 0.8159: 2LPTic uses P(k) = A k^0.9667 T(k)^2 with T from the CAMB transfer file (sent by Tomo Ishiyama, 2026-12-07; k [h/Mpc], T,
1048 rows, k = 1.04e-5 .. 5050 h/Mpc) and A set so that the top-hat sigma(R = 8 Mpc/h) is 0.8159. This script does the same.

(Before 2026-12-07 this file used the website's CAMB P(k) table, linear_pk.txt, rescaled x 1.000499 to sigma_8 = 0.8159. That spectrum differs
from the transfer-file one by 0.04% at 0.3 < k < 10 h/Mpc, +0.2% at k < 0.01 and up to +-0.3-0.7% around the BAO (coarser table sampling).)
"""
import numpy as np

SIGMA8 = 0.8159
N_S = 0.9667

k, T = np.loadtxt("camb_planck2016_tf_z0.dat", unpack=True)


def sigma(k, P, R=8.0):
    x = k * R
    W = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    return np.sqrt(np.trapezoid(P * k**3 * W**2, np.log(k)) / (2 * np.pi**2))


P = k**N_S * T**2
P *= (SIGMA8 / sigma(k, P)) ** 2
hdr = (f"Uchuu linear matter power spectrum at z = 0 for Abacus (ZD_Pk_file_redshift = 0), by make_uchuu_power.py as in Uchuu's 2LPTic:\n"
       f"P = A k^{N_S} T^2, T from camb_planck2016_tf_z0.dat, normalised to sigma_8 = {SIGMA8}\n"
       f"   1:k (h/Mpc)              2:P (Mpc/h)^3")
np.savetxt("Uchuu_power_z0", np.c_[k, P], fmt="%24.12e", header=hdr)
print(f"wrote Uchuu_power_z0: {len(k)} rows, sigma_8 = {sigma(k, P):.6f}")
