#!/usr/bin/env python3
"""Check ~/monofonic-ngenic-png's local f_NL white noise (nc = 256) against fastPM's nc = 256 fields for UNIT-PNG.

    python check_monofonic_png_256.py [test dir]      (default /flare/Abacus/helenshao/ICs/unitpng_png_test256)

Our slabs (noise_fnl0, noise_fnl100: seed 1, DoFixing, DoInversion, png_fNL_local = 0 / 100) are W_NG with delta = W_NG sqrt(C P / V), so
  fastPM WhiteNoiseK           == our f_NL = 0 slabs
  fastPM LinearDensityK(f_NL)  == our f_NL slabs x sqrt(C P_table / V),   C = 0.99638063 (fastPM's sigma_8 renormalisation)
on every mode (fastPM: (k_x, k_y, k_z >= 0) rfft half; ours: slab y = k_y >= 0, element [k_x][k_z]; same axes, check_unit_256.py).
"""
import sys

import numpy as np

T = sys.argv[1] if len(sys.argv) > 1 else "/flare/Abacus/helenshao/ICs/unitpng_png_test256"
U = "/flare/Abacus/helenshao/external/UNIT-PNG_256/PNG-UNIT_256"
n, L, C = 256, 1000.0, 0.9963806346603475
hn = n // 2


def rd(p):
    return np.fromfile(p, np.complex64).reshape(n, n, hn + 1).astype(np.complex128)


def ours(d):
    """our slabs -> fastPM layout (k_x, k_y, k_z >= 0); k_y < 0 from w(kx, -ky, kz) = conj(w(-kx, ky, -kz))."""
    out = np.zeros((n, n, hn + 1), np.complex128)
    for ky in range(hn + 1):
        s = np.fromfile(f"{T}/{d}/output_k_space_slab_y.{ky}", np.complex128).reshape(n, n)     # [k_x][k_z]
        out[:, ky, :] = s[:, :hn + 1]
        if 0 < ky < hn:
            ix = (-np.arange(n)) % n
            iz = (-np.arange(hn + 1)) % n
            out[:, n - ky, :] = np.conj(s[ix][:, iz])
    return out


f, fz = np.fft.fftfreq(n, 1 / n), np.arange(hn + 1)
k = 2 * np.pi / L * np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + fz[None, None, :] ** 2)
m = k > 0
kt, Pt = np.loadtxt(f"{U}/Planck2015Table4LastColumn_matterpower.dat", unpack=True)
amp = np.zeros_like(k)
amp[m] = np.sqrt(C * np.exp(np.interp(np.log(k[m]), np.log(kt), np.log(Pt))) / L**3)

W = rd(f"{U}/seed1_inv_fnl0/WhiteNoiseK/000000")
D = {0: rd(f"{U}/seed1_inv_fnl0/LinearDensityK/000000"), 100: rd(f"{U}/seed1_inv_fnl100/LinearDensityK/000000")}
O = {fnl: ours(f"noise_fnl{fnl}") for fnl in (0, 100)}


def rel(a, b):
    return np.sqrt(np.sum(np.abs(a - b) ** 2) / np.sum(np.abs(b) ** 2))


# fastPM's N-GenIC fill puts unit noise on the Nyquist planes (k_i = n/2); N-GenIC / monofonIC NGENIC leave them zero. They are beyond the
# Nyquist frequency of any Abacus run with N < N_noise and outside the |k| < k_Nyquist sphere used for phi, so compare off those planes.
ny = np.zeros(k.shape, bool)
ny[hn, :, :] = ny[:, hn, :] = ny[:, :, hn] = True
g = m & ~ny
print(f"Nyquist planes: ours all zero {np.all(O[0][ny] == 0)}, fastPM |W| in [{np.abs(W[ny]).min():.6f}, {np.abs(W[ny]).max():.6f}] (excluded below)")
print(f"f_NL = 0:   our slabs vs fastPM WhiteNoiseK: rms rel diff {rel(O[0][g], W[g]):.2e}, max abs diff {np.max(np.abs(O[0][g] - W[g])):.2e}")
for fnl in (0, 100):
    a, b = O[fnl][g] * amp[g], D[fnl][g]
    print(f"f_NL = {fnl:3d}: our slabs x sqrt(C P / V) vs fastPM LinearDensityK: rms rel diff {rel(a, b):.2e}")
dn_o, dn_t = (O[100] - O[0])[m] * amp[m], (D[100] - D[0])[m]
r = np.real(np.vdot(dn_o, dn_t)) / np.sqrt(np.vdot(dn_o, dn_o).real * np.vdot(dn_t, dn_t).real)
print(f"f_NL term only: r = {r:.8f}, amplitude ours/fastPM {np.real(np.vdot(dn_o, dn_t)) / np.vdot(dn_t, dn_t).real:.6f}, "
      f"rms rel diff {rel(dn_o, dn_t):.2e}")
