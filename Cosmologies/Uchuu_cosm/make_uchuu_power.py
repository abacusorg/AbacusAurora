#!/usr/bin/env python3
"""Make Uchuu_power_z0 (the spectrum Abacus reads for the Uchuu-matched box) the way Uchuu's 2LPTic built its spectrum.

    cd Cosmologies/Uchuu_cosm && python make_uchuu_power.py

param_uchuu2000_planck2016 sets WhichSpectrum 0, WhichTransfer 2, FileWithInputTransfer camb_planck2016_tf_z0.dat, PrimordialIndex 0.9667
and Sigma8 0.8159: 2LPTic uses P(k) = A k^0.9667 T(k)^2 with T interpolated from the CAMB transfer file (sent by Tomo Ishiyama, 2026-12-07;
k [h/Mpc], T; 1048 rows, k = 1.04e-5 .. 5050 h/Mpc) and A set so that the top-hat sigma(R = 8 Mpc/h) is 0.8159 ("program normalizes").

The transfer file is sparse at large scales (Delta ln k up to 0.20 at k < 0.05 h/Mpc, 0.08 around the BAO, <= 0.02 above k = 0.3), so the
interpolation between its rows matters at the 0.3-0.6% level there, and Abacus splines whatever table it reads (log P vs log k). This script
therefore writes P on a dense grid (Delta ln k = 0.005), with T interpolated as 2LPTic does, and normalises sigma_8 on that grid.
INTERP = "linear": linear in log T vs log k, as N-GenIC's tabulated-spectrum routine (assumed for Uchuu's 2LPTic until we have its code);
INTERP = "spline": cubic spline in log-log (what CAMB's own P(k) output, linear_pk.txt, agrees with to <= 0.05% above k = 0.05 h/Mpc).
"""
import numpy as np
from scipy.interpolate import CubicSpline

SIGMA8 = 0.8159
N_S = 0.9667
INTERP = "linear"
DLNK = 0.005

k0, T0 = np.loadtxt("camb_planck2016_tf_z0.dat", unpack=True)
k = np.exp(np.arange(np.log(k0[0]), np.log(k0[-1]), DLNK))
if INTERP == "linear":
    T = np.exp(np.interp(np.log(k), np.log(k0), np.log(T0)))
else:
    T = np.exp(CubicSpline(np.log(k0), np.log(T0))(np.log(k)))


def sigma(k, P, R=8.0):
    x = k * R
    W = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    return np.sqrt(np.trapezoid(P * k**3 * W**2, np.log(k)) / (2 * np.pi**2))


P = k**N_S * T**2
P *= (SIGMA8 / sigma(k, P)) ** 2
hdr = (f"Uchuu linear matter power spectrum at z = 0 for Abacus (ZD_Pk_file_redshift = 0), by make_uchuu_power.py as in Uchuu's 2LPTic:\n"
       f"P = A k^{N_S} T^2, T from camb_planck2016_tf_z0.dat ({INTERP} in log-log, resampled at Delta ln k = {DLNK}), sigma_8 = {SIGMA8}\n"
       f"   1:k (h/Mpc)              2:P (Mpc/h)^3")
np.savetxt("Uchuu_power_z0", np.c_[k, P], fmt="%24.12e", header=hdr)
print(f"wrote Uchuu_power_z0: {len(k)} rows ({INTERP}), sigma_8 = {sigma(k, P):.6f}")
