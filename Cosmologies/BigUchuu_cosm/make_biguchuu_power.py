#!/usr/bin/env python3
"""Make BigUchuu_power_z0 (the spectrum Abacus reads for the BigUchuu-matched box) the way BigUchuu's 2LPTic built its spectrum.

    cd Cosmologies/BigUchuu_cosm && python make_biguchuu_power.py

param_planck2018_12800_4gpc_48 (Tomo Ishiyama, 2026-12-10) sets WhichSpectrum 0, WhichTransfer 2,
FileWithInputTransfer camb_planck2018_tf_z0.dat, PrimordialIndex 0.9665, Sigma8 0.8102. In Tomo's code (2LPTnonlocal_public.modified,
power.c): PowerSpec = Norm k^n_s T(k)^2 with T from TransferFunc_Tabulated (linear interpolation of log10 T vs log10 k between the
file's rows, 0 outside them), and Norm = Sigma8^2 / TopHatSigma2(8 Mpc/h), TopHatSigma2 = qromb of 4 pi k^2 W^2 P over k = 0 .. 500/R.
The transfer file has 2 columns, k [h/Mpc] and T (CAMB's unnormalised convention); 1117 rows, k = 1.04e-5 .. 1.01e4 h/Mpc.

This script writes P on a dense grid (Delta ln k = 0.005), T interpolated as 2LPTic does, and normalises sigma_8 on that grid over
k <= 500/8 h/Mpc as 2LPTic does (the standard (2 pi)^-3 convention; N-GenIC's P is (2 pi)^3 smaller, which sigma_8 absorbs).
"""
import numpy as np

SIGMA8 = 0.8102
N_S = 0.9665
DLNK = 0.005
R8 = 8.0

k0, T0 = np.loadtxt("camb_planck2018_tf_z0.dat", unpack=True)
k = np.exp(np.arange(np.log(k0[0]), np.log(k0[-1]), DLNK))
T = 10 ** np.interp(np.log10(k), np.log10(k0), np.log10(T0))


def sigma(k, P, R=R8):
    m = k <= 500.0 / R
    x = k[m] * R
    W = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    return np.sqrt(np.trapezoid(P[m] * k[m]**3 * W**2, np.log(k[m])) / (2 * np.pi**2))


P = k**N_S * T**2
P *= (SIGMA8 / sigma(k, P)) ** 2
hdr = (f"BigUchuu linear matter power spectrum at z = 0 for Abacus (ZD_Pk_file_redshift = 0), by make_biguchuu_power.py as in BigUchuu's 2LPTic:\n"
       f"P = A k^{N_S} T^2, T from camb_planck2018_tf_z0.dat (linear in log-log, resampled at Delta ln k = {DLNK}), sigma_8 = {SIGMA8}\n"
       f"   1:k (h/Mpc)              2:P (Mpc/h)^3")
np.savetxt("BigUchuu_power_z0", np.c_[k, P], fmt="%24.12e", header=hdr)
print(f"wrote BigUchuu_power_z0: {len(k)} rows, k = {k[0]:.3e} .. {k[-1]:.3e} h/Mpc, sigma_8 = {sigma(k, P):.6f}")
