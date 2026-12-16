#!/usr/bin/env python3
"""Mode-by-mode test of a noise cube (mt64_noise_cube output) against Uchuu's IC displacement field (cached by
check_uchuu_phases_snapdir000.py: psi averaged on a 128^3 Lagrangian grid from all 1.05e10 snapdir_000 particles, z = 127).

Prediction psi(k) = i k/k^2 delta(k), delta(k) = e^{i theta} cube(k) sqrt(P_lin(k) M^6/L^3); the complex correlation
C = sum conj(pred) meas / norms is reported as |C| and its phase theta, so a constant phase convention (e.g. the -i of 2LPTic's fNL
branch, or the sign of delta) shows up as arg C. Frame search: 6 axis permutations x 8 reflections.

  check_noise_cube_vs_uchuu.py <cube.bin> <H> <psi_cache.npy>
"""
import sys, itertools
import numpy as np

CUBE, H, CACHE = sys.argv[1], int(sys.argv[2]), sys.argv[3]
M, L, Om, Z = 128, 2000.0, 0.3089, 127.0
COSM = "/home/helenshao/InitialConditions/AbacusAurora-run-uchuu-test/Cosmologies/Uchuu_cosm/Uchuu_power_z0"
acc = np.load(CACHE)
cnt = acc[3].reshape(M, M, M)
s = np.sinc(np.fft.fftfreq(M, 1.0 / M) / M)
win = s[:, None, None] * s[None, :, None] * s[None, None, :]
Pk = [np.fft.fftn(acc[j].reshape(M, M, M) / cnt) / win for j in range(3)]

n = 2 * H - 1
F = np.fromfile(CUBE, np.complex128).reshape(n, n, n)
ks = np.r_[-H + 1:H]
c0 = H - 1


def growth(z):
    a = 1.0 / (1 + z)
    aa = np.linspace(1e-8, a, 400001)
    return np.sqrt(Om / a**3 + 1 - Om) * np.trapezoid(1 / (aa * np.sqrt(Om / aa**3 + 1 - Om)) ** 3, aa)


g = growth(Z) / growth(0.0)
pk = np.loadtxt(COSM)
K = np.stack(np.meshgrid(ks, ks, ks, indexing="ij"))
kint = np.sqrt((K**2).sum(0))
kph = np.maximum(kint * 2 * np.pi / L, 1e-6)
amp = np.sqrt(np.exp(np.interp(np.log(kph), np.log(pk[:, 0]), np.log(pk[:, 1]))) * g**2 * M**6 / L**3)
meas = np.stack([P[K[0] % M, K[1] % M, K[2] % M] for P in Pk])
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
print(f"cube {CUBE}")
print("top frames by |C| over 0.5 < |k_int| < 16 (particle axis j <- cube axis perm[j] x sign; cube axes 0,1,2 = 2LPTic i,j,k):")
for a, C, perm, signs, _ in res[:4]:
    print(f"   perm {perm} signs {signs}: |C| = {a:.5f}, arg C = {np.degrees(np.angle(C)):+7.2f} deg")
print(f"   median |C| over the other {len(res) - 1} frames: {np.median([t[0] for t in res[1:]]):.4f}")
_, C, perm, signs, pred = res[0]
rot = np.exp(-1j * np.angle(C))
print(f"best frame, phase-rotated by {np.degrees(np.angle(C)):+.2f} deg:")
print("   k_int    k [h/Mpc]      r       b^2     modes(x3)")
for lo, hi in zip([0.5, 2, 4, 8, 16, 24, 32], [2, 4, 8, 16, 24, 32, 47]):
    m = (kint >= lo) & (kint < hi)
    c, b = corr(pred, m)
    c, b = (c * rot).real, (b * rot).real
    print(f"  {lo:5.1f}-{hi:4.0f}  {lo*2*np.pi/L:.4f}-{hi*2*np.pi/L:.3f}  {c:+.5f}  {b*b:.5f}   {3 * m.sum()}")
