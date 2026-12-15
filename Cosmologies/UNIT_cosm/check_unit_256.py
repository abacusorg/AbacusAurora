#!/usr/bin/env python3
"""Check our UNIT-PNG inputs against fastPM's nc = 256 fields (Adrian Gutierrez Adame, 2026-12-14; /flare/Abacus/helenshao/external/UNIT-PNG_256).

    python check_unit_256.py

fastPM bigfile blocks WhiteNoiseK and LinearDensityK: complex64, shape (256, 256, 129) = (k_x, k_y, k_z >= 0), k_i in units of 2 pi / 1000.
  1. phases: their WhiteNoiseK vs our monofonIC NGENIC seed-1 4096^3 slabs on the shared modes |k_i| < 128 (N-GenIC is GridRes-nested)
  2. normalisation: LinearDensityK (f_NL = 0) / WhiteNoiseK vs sqrt(P_table / V)
  3. local f_NL: LinearDensityK(f_NL = 100) - LinearDensityK(f_NL = 0) vs our reimplementation of fastPM's recipe
Result (2026-12-14): (1) theirs = -ours/|ours| in every mode (identity axes, no conjugation), max deviation 1e-7;
(2) C = 0.99638063 at every k; (3) r = 1.000000, amplitude 1.00000.
"""
import numpy as np

U = "/flare/Abacus/helenshao/external/UNIT-PNG_256/PNG-UNIT_256"
S = "/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_N4096/noise/output_k_space_slab_y."
n, N, L, h = 256, 4096, 1000.0, 0.6774
V, hn = L**3, n // 2
A_S, N_S, K_P, F_NL = 2.1352e-9, 0.9667, 0.05 / h, 100.0      # fastPM scalar_amp, scalar_spectral_index, scalar_pivot = 0.05 / Mpc


def rd(p):
    return np.fromfile(p, np.complex64).reshape(n, n, hn + 1).astype(np.complex128)


def corr(a, b):
    return np.real(np.vdot(a, b)) / np.sqrt(np.vdot(a, a).real * np.vdot(b, b).real)


W = rd(f"{U}/seed1_inv_fnl0/WhiteNoiseK/000000")
D0 = rd(f"{U}/seed1_inv_fnl0/LinearDensityK/000000")
D1 = rd(f"{U}/seed1_inv_fnl100/LinearDensityK/000000")
f, fz = np.fft.fftfreq(n, 1 / n), np.arange(hn + 1)
ki = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + fz[None, None, :] ** 2)
k = 2 * np.pi / L * ki
m = ki > 0

# ---- 1. phases (rfft half k_z >= 0 of theirs; ours slab y = k_y >= 0 holds [k_x mod N][k_z mod N])
ix = np.r_[0:hn, N - hn + 1:N]
kx = np.r_[0:hn, -hn + 1:0] % n
a, b = [], []
for ky in range(hn):
    s = np.memmap(S + str(ky), np.complex128, "r", shape=(N, N))
    blk = np.asarray(s[np.ix_(ix, np.arange(hn))])              # [k_x, k_z = 0..127]
    t = W[kx][:, ky, :hn]
    a.append(blk.ravel()); b.append(t.ravel())
a, b = np.concatenate(a), np.concatenate(b)
ok = (np.abs(a) > 0) & (np.abs(b) > 0)
a, b = a[ok], b[ok]
dev = np.max(np.abs(b + a / np.abs(a)))
print(f"1. {ok.sum()} shared modes: max |theirs + ours/|ours|| = {dev:.2e}; |theirs| in [{np.abs(b).min():.6f}, {np.abs(b).max():.6f}]  "
      f"-> {'PASS' if dev < 1e-5 else 'FAIL'} (theirs = fixed, inverted ours)")

# ---- 2. normalisation
kt, Pt = np.loadtxt(f"{U}/Planck2015Table4LastColumn_matterpower.dat", unpack=True)
P = np.zeros_like(k)
P[m] = np.exp(np.interp(np.log(k[m]), np.log(kt), np.log(Pt)))
C = (np.abs(D0[m]) ** 2 / np.abs(W[m]) ** 2 / (P[m] / V))
print(f"2. |LinearDensityK / WhiteNoiseK|^2 / (P_table / V): median {np.median(C):.8f}, range [{C.min():.8f}, {C.max():.8f}]")
C = np.median(C)

# ---- 3. local f_NL, fastPM's recipe
Pphi = np.zeros_like(k)
Pphi[m] = 9 / 25 * 2 * np.pi**2 / k[m] ** 3 * A_S * (k[m] / K_P) ** (N_S - 1)
phik = np.where(m & (ki < n / 2), W * np.sqrt(Pphi / V), 0)           # sphere |k| < k_Nyquist (kmax_primordial_over_knyquist = 1)
phi = np.fft.irfftn(phik, s=(n, n, n), axes=(0, 1, 2)) * n**3
q = phi**2
q -= q.mean()
qk = np.fft.rfftn(q) / n**3                                           # aliased square, all output modes kept
pred = np.where(m, F_NL * np.sqrt(C * P / np.where(m, Pphi, 1)) * qk, 0)
dN = D1 - D0
amp = np.real(np.vdot(pred[m], dN[m])) / np.vdot(pred[m], pred[m]).real
print(f"3. f_NL term: r = {corr(pred[m], dN[m]):.6f}, amplitude {amp:.5f}; NG/G rms {np.sqrt(np.mean(np.abs(dN[m])**2) / np.mean(np.abs(D0[m])**2)):.4f}")
