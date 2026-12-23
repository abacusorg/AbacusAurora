#!/usr/bin/env python3
"""Mode-by-mode test of an Abacus run's early displacement field against the mt64 white noise predicted independently of the slab files.

Abacus: all particles of one time slice (pid -> lattice (i, j, k) of N^3, positions in [-L/2, L/2)), psi = pos - q, averaged on the M^3
Lagrangian grid (cell-average window divided out; CHECK_M = N for the full lattice, which avoids the averaging's aliasing). Prediction: psi(k) = i k/k^2 delta(k), delta(k) = cube(k) sqrt(P(k, z=0) M^6/L^3) D(z)/D(0),
with cube from mt64_noise_cube (cube axes 0, 1, 2 = 2LPTic i, j, k) and P from the cosmology's ZD_Pk_filename. For the best of 48 frames
(axis permutations x reflections of the cube), per |k| shell: r and the amplitude ratio of the correlated part (b = 1 expected; growth is
linear LCDM without radiation). Expected: identity frame (Abacus (x, y, z) = 2LPTic (i, j, k)), r -> 1 and b -> 1 at low k.

  check_abacus_ics_vs_mt64_cube.py <slice dir> <N> <z> <cube.bin> <H> <power file> <L> <Omega_m>
"""
import os, sys, glob, itertools
import numpy as np
from abacusnbody.data.read_abacus import read_asdf

SL, N, Z, CUBE, H, PK, L, Om = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5]), sys.argv[6], \
    float(sys.argv[7]), float(sys.argv[8])
M = int(os.environ.get("CHECK_M", 128))   # Lagrangian grid; CHECK_M = N uses every particle as its own cell (no averaging, no aliasing)
acc = np.zeros((4, M**3))
for fn in sorted(glob.glob(f"{SL}/**/*.asdf", recursive=True)):
    t = read_asdf(fn, load=("pos", "pid"))
    q = np.asarray(t["pid"], np.int64)
    d = np.asarray(t["pos"], np.float64) + L / 2 - q * (L / N)
    d -= L * np.round(d / L)
    c = q * M // N
    cell = (c[:, 0] * M + c[:, 1]) * M + c[:, 2]
    acc[3] += np.bincount(cell, minlength=M**3)
    for j in range(3):
        acc[j] += np.bincount(cell, weights=d[:, j], minlength=M**3)
print(f"Abacus: {acc[3].sum():.0f} particles, min/max per cell {acc[3].min():.0f}/{acc[3].max():.0f}")
cnt = acc[3].reshape(M, M, M)
s = np.sinc(np.fft.fftfreq(M, 1.0 / M) / M)
win = s[:, None, None] * s[None, :, None] * s[None, None, :] if M < N else 1.0
A = [np.fft.fftn(acc[j].reshape(M, M, M) / cnt) / win for j in range(3)]

n = 2 * H - 1
F = np.fromfile(CUBE, np.complex128).reshape(n, n, n)
ks = np.r_[-H + 1:H]
c0 = H - 1


def growth(z):
    a = 1.0 / (1 + z)
    aa = np.linspace(1e-8, a, 400001)
    return np.sqrt(Om / a**3 + 1 - Om) * np.trapezoid(1 / (aa * np.sqrt(Om / aa**3 + 1 - Om)) ** 3, aa)


g = growth(Z) / growth(0.0)
pk = np.loadtxt(PK)
K = np.stack(np.meshgrid(ks, ks, ks, indexing="ij"))
kint = np.sqrt((K**2).sum(0))
kph = np.maximum(kint * 2 * np.pi / L, 1e-6)
amp = np.sqrt(np.exp(np.interp(np.log(kph), np.log(pk[:, 0]), np.log(pk[:, 1]))) * g**2 * M**6 / L**3)
meas = np.stack([P[K[0] % M, K[1] % M, K[2] % M] for P in A])
with np.errstate(invalid="ignore", divide="ignore"):
    fac = np.where(kint > 0, 1j * K * (2 * np.pi / L) / kph**2, 0)


def corr(pred, m):
    num = np.sum(np.conj(pred[:, m]) * meas[:, m])
    return num / np.sqrt(np.sum(np.abs(pred[:, m])**2) * np.sum(np.abs(meas[:, m])**2)), num / np.sum(np.abs(pred[:, m])**2)


sel = (kint > 0.5) & (kint < 16)
res = []
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        idx = [None] * 3
        for j in range(3):
            idx[perm[j]] = signs[j] * K[j] + c0
        pred = fac * F[idx[0], idx[1], idx[2]] * amp
        C, _ = corr(pred, sel)
        res.append((abs(C), C, perm, signs, pred))
res.sort(key=lambda t: -t[0])
print(f"cube {CUBE}, P(k) {PK}, L {L:g}, Omega_m {Om:g}, z {Z:g}: D(z)/D(0) = {g:.6f}")
print("top frames by |C| over 0.5 < |k_int| < 16 (Abacus axis j <- cube axis perm[j] x sign; cube axes 0,1,2 = 2LPTic i,j,k):")
for a, C, perm, signs, _ in res[:4]:
    print(f"   perm {perm} signs {signs}: |C| = {a:.5f}, arg C = {np.degrees(np.angle(C)):+7.2f} deg")
print(f"   median |C| over the other {len(res) - 1} frames: {np.median([t[0] for t in res[1:]]):.4f}")
_, C, perm, signs, pred = res[0]
print("best frame (no phase rotation applied):")
print("   k_int    k [h/Mpc]      r     ratio b    modes(x3)")
for lo, hi in zip([0.5, 2, 4, 8, 16, 24, 32], [2, 4, 8, 16, 24, 32, 47]):
    m = (kint >= lo) & (kint < hi)
    c, b = corr(pred, m)
    print(f"  {lo:5.1f}-{hi:4.0f}  {lo*2*np.pi/L:.4f}-{hi*2*np.pi/L:.3f}  {c.real:+.5f}  {b.real:.5f}   {3 * m.sum()}")
