#!/usr/bin/env python3
"""Side by side: our simulated DM density at Tomo Ishiyama's z = 13.9 snapshot and the predicted linear field from the noise, both smoothed
with the same Gaussian kernel, with his Rockstar halos overlaid.

  snapshot:  all particles of an Abacus time slice (asdf), CIC-assigned to M^3 in BigUchuu's [0, L) frame (Abacus positions + L/2)
  predicted: delta(k) = W(k) sqrt(P(k)) from all modes |f| < M/2 of the noise slabs (2LPTic grid (i, j, k) = (x, y, z))
Both are smoothed with exp(-k^2 R^2 / 2), normalised to their own standard deviation, and averaged over the slab z0 <= z < z0 + dz.
Reported: the correlation of the two smoothed 3D fields, and nu at the halo positions (trilinear) in each.
The raw Fourier fields are cached (<out>_cache.npz) so other R / slabs replot quickly.

  PYTHONPATH=~/src/abacusutils python plot_snapshot_vs_halos.py <slice dir> <catalog> <noise stem> <N0> <power file> <L> <M> <R> <z0> <dz> <out>
"""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SL, CAT, NOISE, N0, PK, L, M, R, Z0, DZ, OUT = (sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], float(sys.argv[6]),
                                                int(sys.argv[7]), float(sys.argv[8]), float(sys.argv[9]), float(sys.argv[10]), sys.argv[11])
h = M // 2
kf = 2 * np.pi / L
ki = np.fft.fftfreq(M, 1.0 / M) * kf
K = np.sqrt(ki[:, None, None] ** 2 + ki[None, :, None] ** 2 + (np.arange(h + 1) * kf)[None, None, :] ** 2)   # rfftn layout of [x, y, z]
CACHE = OUT + "_cache.npz"

if os.path.exists(CACHE):
    c = np.load(CACHE); Fs, Fp, npart = c["Fs"], c["Fp"], int(c["npart"])
    print(f"cached fields from {CACHE}")
else:
    from abacusnbody.data.read_abacus import read_asdf
    g = np.zeros(M**3)
    npart = 0
    for fn in sorted(glob.glob(f"{SL}/**/*.asdf", recursive=True)):
        p = (np.asarray(read_asdf(fn, load=("pos",))["pos"], np.float64) + L / 2) % L
        u = p / L * M; i0 = np.floor(u).astype(np.int64); w = u - i0
        for dx in (0, 1):
            wx = w[:, 0] if dx else 1 - w[:, 0]
            for dy in (0, 1):
                wy = w[:, 1] if dy else 1 - w[:, 1]
                for dz in (0, 1):
                    wz = w[:, 2] if dz else 1 - w[:, 2]
                    idx = (((i0[:, 0] + dx) % M) * M + (i0[:, 1] + dy) % M) * M + (i0[:, 2] + dz) % M
                    g += np.bincount(idx, weights=wx * wy * wz, minlength=M**3)
        npart += len(p)
        print(f"  {os.path.basename(fn)}: {npart} particles so far", flush=True)
    d = g.reshape(M, M, M) / g.mean() - 1
    print(f"snapshot: {npart} particles from {SL}; CIC delta rms on {M}^3 = {d.std():.4f}")
    Fs = np.fft.rfftn(d).astype(np.complex64)
    del g, d
    # predicted field: slab y holds 2LPTic j = y, element [i, k]; build A[i, k, j], then reorder to the [x, y, z] rfft layout
    f = np.r_[0:h, -h + 1:0]
    src, dst = f % N0, f % M
    def read_slab(j):
        a = np.memmap(f"{NOISE}_y.{j}", np.float32, "r", shape=(N0, N0, 2))
        s = np.asarray(a[src][:, src])
        return j, s[..., 0] + 1j * s[..., 1]
    A = np.zeros((M, M, h + 1), np.complex64)
    with ThreadPoolExecutor(16) as ex:
        for j, s in ex.map(read_slab, range(h)):
            A[np.ix_(dst, dst, [j])] = s[..., None]
    kp, pp = np.loadtxt(PK, unpack=True)
    sq = np.zeros_like(K); sq[K > 0] = np.sqrt(np.exp(np.interp(np.log(K[K > 0]), np.log(kp), np.log(pp))))   # |k| is the same in (i, k, j)
    dp = np.fft.irfftn(A * sq, s=(M, M, M), axes=(0, 1, 2))           # (x, z, y)
    dp = np.ascontiguousarray(np.transpose(dp, (0, 2, 1)))             # [x, y, z]
    Fp = np.fft.rfftn(dp).astype(np.complex64)
    del A, dp
    np.savez(CACHE, Fs=Fs, Fp=Fp, npart=npart)

def smooth(F):
    d = np.fft.irfftn(F * np.exp(-0.5 * (K * R) ** 2), s=(M, M, M))
    return (d / d.std()).astype(np.float32)

ds, dp = smooth(Fs), smooth(Fp)
rho = np.mean(ds * dp)
print(f"R = {R} Mpc/h: correlation of smoothed snapshot and predicted fields (3D, all cells) = {rho:.4f}")

pos = np.loadtxt(CAT, usecols=(8, 9, 10), comments="#") % L
def interp(field, p):
    u = p / L * M; i0 = np.floor(u).astype(int); w = u - i0; out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wt = (w[:, 0] if dx else 1 - w[:, 0]) * (w[:, 1] if dy else 1 - w[:, 1]) * (w[:, 2] if dz else 1 - w[:, 2])
                out = out + wt * field[(i0[:, 0] + dx) % M, (i0[:, 1] + dy) % M, (i0[:, 2] + dz) % M]
    return out
stats = {}
for name, d in (("snapshot", ds), ("predicted", dp)):
    v = interp(d, pos)
    stats[name] = v
    print(f"  {name}: all {len(pos)} halos at mean nu = {v.mean():+.2f}, fraction nu > 0 = {np.mean(v > 0):.3f}, nu > 2 = {np.mean(v > 2):.3f}")

cells = np.arange(M) * L / M
zsel = (cells >= Z0) & (cells < Z0 + DZ)
insl = (pos[:, 2] >= Z0) & (pos[:, 2] < Z0 + DZ)
ph = pos[insl]
maps = {n: d[:, :, zsel].mean(axis=2) for n, d in (("snapshot", ds), ("predicted", dp))}
for n in maps:
    maps[n] /= maps[n].std()
print(f"slab {Z0} <= z < {Z0 + DZ}: {zsel.sum()} cells, {insl.sum()} halos")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ZOOM = (1500.0, 2500.0)
fig, axs = plt.subplots(2, 2, figsize=(15, 14.6), constrained_layout=True)
titles = {"snapshot": f"Abacus 1280$^3$ DM density at z = 13.93 ({npart / 1e9:.2f}e9 particles)",
          "predicted": "predicted linear field from the noise ($W\\sqrt{P}$)"}
for col, n in enumerate(("snapshot", "predicted")):
    for row, (lo, hi) in enumerate(((0.0, L), ZOOM)):
        a = axs[row, col]
        im = a.imshow(maps[n].T, origin="lower", extent=(0, L, 0, L), cmap="RdBu_r", vmin=-3, vmax=3, interpolation="nearest")
        a.scatter(ph[:, 0], ph[:, 1], s=14 if row == 0 else 70, facecolor="none", edgecolor="k", lw=1.0 if row == 0 else 1.8,
                  label=f"Tomo's z = 13.9 halos in the slab ({len(ph)})")
        a.set_xlim(lo, hi); a.set_ylim(lo, hi); a.set_xlabel("x [Mpc/$h$]"); a.set_ylabel("y [Mpc/$h$]")
        v = stats[n]
        a.set_title(f"{titles[n]}{'' if row == 0 else ', zoom'}\nall {len(pos)} halos: mean $\\nu$ = {v.mean():+.2f}, "
                    f"{np.mean(v > 0):.0%} on overdensities", fontsize=12)
        if row == 0:
            for s in ZOOM:
                a.plot(ZOOM, [s, s], color="0.3", lw=0.8); a.plot([s, s], ZOOM, color="0.3", lw=0.8)
            if col == 0:
                a.legend(loc="upper right", fontsize=10, framealpha=0.9)
cb = fig.colorbar(im, ax=axs, shrink=0.6, pad=0.01)
cb.set_label(rf"$\delta_R/\sigma$ (Gaussian smoothing $R = {R:g}$ Mpc/$h$, averaged over the slab)")
fig.suptitle(f"BigUchuu LOCAL_FNL: simulated vs predicted density, slab {Z0:g} $\\leq$ z < {Z0 + DZ:g} Mpc/$h$ "
             f"(3D correlation of the two smoothed fields: {rho:.3f})", fontsize=15)
fig.savefig(OUT + ".png", dpi=110)
print(f"wrote {OUT}.png")
