#!/usr/bin/env python3
"""End-to-end check against BigUchuu itself: cross-correlate an Abacus run's early density field with BigUchuu's Rockstar halos.

Both fields are CIC-assigned to M^3 in BigUchuu's [0, L) frame (Abacus positions + L/2), and r = sum conj(delta_A) delta_h / norms is
computed per |k| shell for modes 0 < |k_int| < H, best of 48 frames of the Abacus field reported with the identity frame. If our ICs
have BigUchuu's phases, r > 0 in the identity frame at the level the halos allow (shot noise: ~0.05 for the 6561 z = 13.9 halos);
with the wrong convention (a Hilbert transform of the right field) r ~ 0 in every frame.

  check_density_vs_halos.py <Abacus slice dir> <rockstar catalog> <L> [H]
"""
import sys, glob, itertools
import numpy as np
from abacusnbody.data.read_abacus import read_asdf

SL, CAT, L = sys.argv[1], sys.argv[2], float(sys.argv[3])
H = int(sys.argv[4]) if len(sys.argv) > 4 else 64
M = 256


def cic(pos, grid):
    u = pos / L * M
    i0 = np.floor(u).astype(np.int64)
    f = u - i0
    for dx in (0, 1):
        wx = f[:, 0] if dx else 1 - f[:, 0]
        for dy in (0, 1):
            wy = f[:, 1] if dy else 1 - f[:, 1]
            for dz in (0, 1):
                wz = f[:, 2] if dz else 1 - f[:, 2]
                idx = (((i0[:, 0] + dx) % M) * M + (i0[:, 1] + dy) % M) * M + (i0[:, 2] + dz) % M
                grid += np.bincount(idx, weights=wx * wy * wz, minlength=M**3)


ga = np.zeros(M**3)
na = 0
for fn in sorted(glob.glob(f"{SL}/**/*.asdf", recursive=True)):
    p = np.asarray(read_asdf(fn, load=("pos",))["pos"], np.float64)
    cic((p + L / 2) % L, ga)
    na += len(p)
gh = np.zeros(M**3)
xyz = np.loadtxt(CAT, usecols=(8, 9, 10), comments="#") % L
cic(xyz, gh)
print(f"Abacus {SL}: {na} particles; halos {CAT}: {len(xyz)}")
A = np.fft.fftn(ga.reshape(M, M, M) / ga.mean() - 1)
Dh = np.fft.fftn(gh.reshape(M, M, M) / gh.mean() - 1)

ks = np.r_[-H + 1:H]
K = np.stack(np.meshgrid(ks, ks, ks, indexing="ij"))
kint = np.sqrt((K**2).sum(0))
use = (kint > 0) & (kint < H - 0.5)
meas = Dh[K[0] % M, K[1] % M, K[2] % M]


def framed(perm, signs):
    """Abacus field in the halo frame: halo axis j <- Abacus axis perm[j] x signs[j]."""
    idx = [None] * 3
    for j in range(3):
        idx[perm[j]] = signs[j] * K[j] % M
    return A[idx[0], idx[1], idx[2]]


def corr(a, m):
    return (np.sum(np.conj(a[m]) * meas[m]) / np.sqrt(np.sum(np.abs(a[m])**2) * np.sum(np.abs(meas[m])**2))).real


sig = 1 / np.sqrt(use.sum())
res = sorted(((corr(framed(p, s), use), p, s) for p in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)),
             key=lambda t: -abs(t[0]))
print(f"modes 0 < |k_int| < {H - 0.5}: null sigma of r = {sig:.4f}")
for r, p, s in res[:3]:
    print(f"   perm {p} signs {s}: r = {r:+.4f} ({r / sig:+.1f} sigma)")
print(f"   median |r| over the other 47 frames: {np.median([abs(t[0]) for t in res[1:]]):.4f}")
a = framed((0, 1, 2), (1, 1, 1))
print("identity frame per shell:   k_int      k [h/Mpc]       r      null sigma")
for lo, hi in zip([0.5, 4, 8, 16, 32, 48], [4, 8, 16, 32, 48, H - 0.5]):
    m = use & (kint >= lo) & (kint < hi)
    print(f"                          {lo:5.1f}-{hi:4.1f}  {lo*2*np.pi/L:.4f}-{hi*2*np.pi/L:.4f}  {corr(a, m):+.4f}   {1/np.sqrt(m.sum()):.4f}")
r = corr(a, use)
print(f"identity frame, all modes: r = {r:+.4f} ({r / sig:+.1f} sigma)")
