#!/usr/bin/env python3
"""Make Uchuu_power_z0 (the spectrum Abacus reads for the Uchuu-matched box) from Uchuu's published linear P(k).

    cd Cosmologies/Uchuu_cosm && python make_uchuu_power.py

Input: linear_pk.txt = Uchuu's CAMB linear matter power spectrum at z = 0 (https://www.skiesanduniverses.org/resources/
camb_uchuu_matterpower_z0.dat, identical apart from a final newline): k [h/Mpc], P [(Mpc/h)^3], 887 rows, k = 1e-4 .. 4962.5 h/Mpc.

Its own sigma_8 (top hat, R = 8 Mpc/h) is 0.81570, not Uchuu's 0.8159. 2LPTic, like N-GenIC, normally renormalises the input table to its
Sigma8 parameter, so by default this script rescales the table to sigma_8 = 0.8159 (0.05% in power). Whether Uchuu's 2LPTic did
so is to be confirmed from its parameter file; RESCALE = False keeps the table as published.
"""
import numpy as np

SIGMA8 = 0.8159
RESCALE = True

k, P = np.loadtxt("linear_pk.txt", unpack=True)


def sigma(k, P, R=8.0):
    x = k * R
    W = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    return np.sqrt(np.trapezoid(P * k**3 * W**2, np.log(k)) / (2 * np.pi**2))


s8 = sigma(k, P)
f = (SIGMA8 / s8) ** 2 if RESCALE else 1.0
hdr = (f"Uchuu linear matter power spectrum at z = 0 for Abacus (ZD_Pk_file_redshift = 0), from linear_pk.txt (Uchuu's CAMB table)\n"
       f"by make_uchuu_power.py: table sigma_8 = {s8:.6f}; " + (f"rescaled x {f:.8f} to sigma_8 = {SIGMA8}" if RESCALE else "not rescaled") + "\n"
       f"   1:k (h/Mpc)              2:P (Mpc/h)^3")
np.savetxt("Uchuu_power_z0", np.c_[k, P * f], fmt="%24.12e", header=hdr)
print(f"table sigma_8 = {s8:.6f}; wrote Uchuu_power_z0 (factor {f:.8f}; sigma_8 now {sigma(k, P * f):.6f})")
