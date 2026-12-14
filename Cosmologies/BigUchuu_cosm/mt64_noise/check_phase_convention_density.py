#!/usr/bin/env python3
"""Which phase convention made a set of ICs? Cross-correlate a measured density field with the mt64 white noise.

2LPTic (2LPTnonlocal_public.modified) draws the same mode values W(k) = sqrt(-ln u) e^{i phase} in both builds, but
  -DONLY_GAUSSIAN :  cdisp = i k/k^2 W sqrt(P)      ->  delta_lin(k) = -i k . cdisp = +W sqrt(P)
  -DLOCAL_FNL      :  cdisp =   k/k^2 W sqrt(P)      ->  delta_lin(k) = -i W sqrt(P)        (Fnl = 0)
(main.c lines 369-372 vs 554-555 and 1006-1007; FFTW's backward transform e^{+ikx}, which numpy's fftn inverts.)
2LPTic draws W on half of k-space (k_z > 0; in the k_z = 0 plane k_x > 0, and k_x = 0, k_y > 0) and fills the other half by Hermitian
symmetry, so for the real field the LOCAL_FNL build is delta_fNL(k) = -i s(k) W sqrt(P), s = +1 on the drawn half and -1 on the mirrored
half: a Hilbert transform of the Gaussian field, uncorrelated with it. Both predictions are tested, each with the correlation
r = sum conj(pred) delta_meas / norms over all modes (real, since both fields are real). Any tracer whose large-scale density follows
delta_lin with positive bias works:
halos at high z (delta_h = b delta_lin + shot noise) or the particles of an early snapshot.

Input positions are put in BigUchuu's [0, L) frame (2LPTic grid (i, j, k) = (x, y, z)), CIC-assigned to an M^3 grid and
Fourier transformed; modes 0 < |k_int| < H are compared with the cube (cube axes 0, 1, 2 = 2LPTic i, j, k), over 48 frames
(axis permutations x reflections). A second cube from another seed gives the null distribution.

  check_phase_convention_density.py rockstar <catalog> <cube> <null cube> <H> <power file> <L>
  check_phase_convention_density.py abacus   <slice dir> <cube> <null cube> <H> <power file> <L>   (positions in [-L/2, L/2))
"""
import sys, glob, itertools
import numpy as np

KIND, SRC, CUBE, NULL, H, PK, L = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6], float(sys.argv[7])
M = 256


def cic(pos, grid):
    """Add CIC weights of positions in [0, L) to grid (M^3, flattened)."""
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


grid = np.zeros(M**3)
ntot = 0
if KIND == "rockstar":
    xyz = np.loadtxt(SRC, usecols=(8, 9, 10), comments="#") % L
    cic(xyz, grid)
    ntot = len(xyz)
    print(f"{SRC}: {ntot} halos")
elif KIND == "abacus":
    from abacusnbody.data.read_abacus import read_asdf
    for fn in sorted(glob.glob(f"{SRC}/**/*.asdf", recursive=True)):
        p = np.asarray(read_asdf(fn, load=("pos",))["pos"], np.float64)
        cic((p + L / 2) % L, grid)
        ntot += len(p)
    print(f"{SRC}: {ntot} particles (shifted by +L/2 into BigUchuu's [0, L) frame)")
else:
    sys.exit(f"unknown input kind {KIND}")
delta = grid.reshape(M, M, M) / grid.mean() - 1
D = np.fft.fftn(delta)

n = 2 * H - 1
c0 = H - 1
ks = np.r_[-H + 1:H]
K = np.stack(np.meshgrid(ks, ks, ks, indexing="ij"))
kint = np.sqrt((K**2).sum(0))
pk = np.loadtxt(PK)
kph = np.maximum(kint * 2 * np.pi / L, 1e-6)
amp = np.sqrt(np.exp(np.interp(np.log(kph), np.log(pk[:, 0]), np.log(pk[:, 1]))))
meas = D[K[0] % M, K[1] % M, K[2] % M]
use = (kint > 0) & (kint < H - 0.5)


def framed(F, perm, signs):
    """Cube values in the measured frame: measured axis j <- cube axis perm[j] x signs[j]."""
    idx = [None] * 3
    for j in range(3):
        idx[perm[j]] = signs[j] * K[j] + c0
    return F[idx[0], idx[1], idx[2]] * amp


def corr(pred, m):
    num = np.sum(np.conj(pred[m]) * meas[m])
    return num / np.sqrt(np.sum(np.abs(pred[m])**2) * np.sum(np.abs(meas[m])**2))


# s(k) in cube coordinates: the half 2LPTic draws (+1) and the half it mirrors (-1)
Kc = K
s_half = np.where(Kc[2] != 0, np.sign(Kc[2]), np.where(Kc[0] != 0, np.sign(Kc[0]), np.sign(Kc[1])))
frames = [(p, s) for p in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)]
nmodes = use.sum() // 2           # independent modes (Hermitian pairs)
sig = 1 / np.sqrt(2 * nmodes)     # null sigma of r (real part over n independent complex modes)
print(f"modes 0 < |k_int| < {H - 0.5} (k < {(H - 0.5) * 2 * np.pi / L:.3f} h/Mpc): {nmodes} independent; null sigma of r = {sig:.4f}")
F0 = np.fromfile(CUBE, np.complex128).reshape(n, n, n)
FN = np.fromfile(NULL, np.complex128).reshape(n, n, n)
cubes = {"Gauss": F0, "fNL": -1j * s_half * F0, "null Gauss": FN, "null fNL": -1j * s_half * FN}
best = {}
for name, F in cubes.items():
    res = sorted((((corr(framed(F, p, s), use)).real, p, s) for p, s in frames), key=lambda t: -abs(t[0]))
    best[name] = res
    r, p, s = res[0]
    print(f"  {name:10s} prediction: best of 48 frames r = {r:+.4f} ({r / sig:+.1f} sigma) at perm {p} signs {s}; "
          f"identity frame r = {[t[0] for t in res if t[1] == (0, 1, 2) and t[2] == (1, 1, 1)][0]:+.4f}; "
          f"median |r| {np.median([abs(t[0]) for t in res]):.4f}")
print("identity frame (BigUchuu (x, y, z) = 2LPTic (i, j, k)), per shell:")
print("   k_int      k [h/Mpc]      r_Gauss   r_fNL    null sigma   modes")
pg, pf = framed(cubes["Gauss"], (0, 1, 2), (1, 1, 1)), framed(cubes["fNL"], (0, 1, 2), (1, 1, 1))
for lo, hi in zip([0.5, 4, 8, 16, 32, 48], [4, 8, 16, 32, 48, H - 0.5]):
    m = use & (kint >= lo) & (kint < hi)
    nm = m.sum() // 2
    print(f"  {lo:5.1f}-{hi:4.1f}  {lo*2*np.pi/L:.4f}-{hi*2*np.pi/L:.4f}  {corr(pg, m).real:+.4f}  {corr(pf, m).real:+.4f}    {1/np.sqrt(2*nm):.4f}   {nm}")
rg, rf = corr(pg, use).real, corr(pf, use).real
verdict = "-DONLY_GAUSSIAN" if rg > 5 * sig and abs(rf) < 3 * sig else "-DLOCAL_FNL" if rf > 5 * sig and abs(rg) < 3 * sig else "undecided"
print(f"all modes, identity frame: r_Gauss = {rg:+.4f} ({rg / sig:+.1f} sigma), r_fNL = {rf:+.4f} ({rf / sig:+.1f} sigma)  ->  {verdict}")
