#!/usr/bin/env python3
"""Compare an Abacus run's Lagrangian displacement field directly with Uchuu's own ICs (no noise model in between).

Abacus: all particles of one time slice (pid -> lattice (i, j, k) of N^3, positions in [-L/2, L/2)), psi = pos - q, averaged on the
M^3 Lagrangian grid. Uchuu: the cached M^3 field of check_uchuu_phases_snapdir000.py (snapdir_000, z = 127). Per |k| shell, for the best of
48 frames (axis permutations x reflections of the Abacus field): r and the amplitude ratio |psi_Abacus| / |psi_Uchuu| of the correlated part,
expected D(z)/D(127) (linear theory, Omega_m = 0.3089).

  compare_abacus_vs_uchuu_ics.py <Abacus slice dir> <N> <z> <uchuu psi cache .npy>
"""
import sys, glob, itertools
import numpy as np
from abacusnbody.data.read_abacus import read_asdf

SL, N, Z, CACHE = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
M, L, Om = 128, 2000.0, 0.3089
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
U = np.load(CACHE)


def field(a):
    cnt = a[3].reshape(M, M, M)
    return np.stack([np.fft.fftn(a[j].reshape(M, M, M) / cnt) for j in range(3)])


A, B = field(acc), field(U)        # both cell averages over the same Lagrangian cells: same window, no deconvolution needed
H = 48
ks = np.r_[-H + 1:H]
K = np.stack(np.meshgrid(ks, ks, ks, indexing="ij"))
kint = np.sqrt((K**2).sum(0))
Bk = B[:, K[0] % M, K[1] % M, K[2] % M]


def growth(z):
    a = 1.0 / (1 + z)
    aa = np.linspace(1e-8, a, 400001)
    return np.sqrt(Om / a**3 + 1 - Om) * np.trapezoid(1 / (aa * np.sqrt(Om / aa**3 + 1 - Om)) ** 3, aa)


expect = growth(Z) / growth(127.0)
sel = (kint > 0.5) & (kint < 16)
res = []
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        # Uchuu axis j <- Abacus axis perm[j] with sign signs[j] (a reflection flips both the k argument and the component)
        idx = [None] * 3
        for j in range(3):
            idx[perm[j]] = signs[j] * K[j] % M
        Ak = np.stack([signs[j] * A[perm[j]][idx[0], idx[1], idx[2]] for j in range(3)])
        num = np.real(np.sum(np.conj(Bk[:, sel]) * Ak[:, sel]))
        r = num / np.sqrt(np.sum(np.abs(Bk[:, sel])**2) * np.sum(np.abs(Ak[:, sel])**2))
        res.append((r, perm, signs, Ak))
res.sort(key=lambda t: -abs(t[0]))
for r, perm, signs, _ in res[:3]:
    print(f"   Uchuu axes <- Abacus axes {perm}, signs {signs}: r(0.5 < |k_int| < 16) = {r:+.5f}")
print(f"   median |r| over the other {len(res) - 1} frames: {np.median([abs(t[0]) for t in res[1:]]):.4f}")
r, perm, signs, Ak = res[0]
print(f"best frame; expected amplitude ratio D({Z:g})/D(127) = {expect:.5f}")
print("   k_int    k [h/Mpc]      r      ratio/expected   modes(x3)")
for lo, hi in zip([0.5, 2, 4, 8, 16, 24, 32], [2, 4, 8, 16, 24, 32, 47]):
    m = (kint >= lo) & (kint < hi)
    num = np.real(np.sum(np.conj(Bk[:, m]) * Ak[:, m]))
    rr = num / np.sqrt(np.sum(np.abs(Bk[:, m])**2) * np.sum(np.abs(Ak[:, m])**2))
    ratio = num / np.sum(np.abs(Bk[:, m])**2)
    print(f"  {lo:5.1f}-{hi:4.0f}  {lo*2*np.pi/L:.4f}-{hi*2*np.pi/L:.3f}  {rr:+.5f}   {ratio/expect:.5f}   {3 * m.sum()}")
