#!/usr/bin/env python3
"""Slice of BigUchuu's predicted initial density field, from each noise convention, with Tomo Ishiyama's z = 13.9 Rockstar halos overlaid.

The linear field delta_R(k) = W(k) sqrt(P(k)) exp(-k^2 R^2 / 2) is built on an M^3 grid from all modes |f| < M/2 of the noise slabs (as in
check_halo_peaks.py; BigUchuu's [0, L) frame, 2LPTic grid (i, j, k) = (x, y, z)), averaged over the cells of a slab z0 <= z < z0 + dz and
shown in units of its own standard deviation; halos in the same slab are overlaid. Top: full box; bottom: a zoom.

  python plot_halo_slice.py <catalog> <fnl stem> <gauss stem> <N0> <power file> <L> <M> <R> <z0> <dz> <out prefix>
"""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

CAT, FNL, GAU, N0, PK, L, M, R, Z0, DZ, OUT = (sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], float(sys.argv[6]),
                                               int(sys.argv[7]), float(sys.argv[8]), float(sys.argv[9]), float(sys.argv[10]), sys.argv[11])
h = M // 2
f = np.r_[0:h, -h + 1:0]
src, dst = f % N0, f % M

def read_slab(stem, j):
    a = np.memmap(f"{stem}_y.{j}", np.float32, "r", shape=(N0, N0, 2))
    s = np.asarray(a[src][:, src])
    return j, s[..., 0] + 1j * s[..., 1]

def load(stem):
    A = np.zeros((M, M, h + 1), np.complex64)          # axes (i, k, j), half spectrum along j
    with ThreadPoolExecutor(16) as ex:
        for j, s in ex.map(lambda j: read_slab(stem, j), range(h)):
            A[np.ix_(dst, dst, [j])] = s[..., None]
    return A

kf = 2 * np.pi / L
ki = np.fft.fftfreq(M, 1.0 / M) * kf
K = np.sqrt(ki[:, None, None] ** 2 + ki[None, :, None] ** 2 + (np.arange(h + 1) * kf)[None, None, :] ** 2)
kp, pp = np.loadtxt(PK, unpack=True)
filt = np.zeros_like(K)
filt[K > 0] = np.sqrt(np.exp(np.interp(np.log(K[K > 0]), np.log(kp), np.log(pp)))) * np.exp(-0.5 * (K[K > 0] * R) ** 2)

pos = np.loadtxt(CAT, usecols=(8, 9, 10), comments="#") % L
cells = np.arange(M) * L / M                           # field sample n sits at n L / M
zsel = (cells >= Z0) & (cells < Z0 + DZ)
insl = (pos[:, 2] >= Z0) & (pos[:, 2] < Z0 + DZ)
ph = pos[insl]
print(f"slab {Z0:.1f} <= z < {Z0 + DZ:.1f} Mpc/h: {zsel.sum()} cells deep, {insl.sum()} of {len(pos)} halos")

maps = {}
for name, stem in (("LOCAL_FNL", FNL), ("Gaussian", GAU)):
    d = np.fft.irfftn(load(stem) * filt, s=(M, M, M), axes=(0, 1, 2))     # (x, z, y)
    sl = d[:, zsel, :].mean(axis=1)                    # (x, y)
    maps[name] = sl / sl.std()
    del d
    ix = np.floor(ph[:, 0] / L * M).astype(int) % M; iy = np.floor(ph[:, 1] / L * M).astype(int) % M
    v = maps[name][ix, iy]
    print(f"  {name}: slab map at the {len(ph)} halos: mean {v.mean():+.2f} sigma, fraction > 0: {np.mean(v > 0):.2f}")
    maps[name + "_v"] = v

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ZOOM = (1500.0, 2500.0)                                # x, y range of the zoom
fig, axs = plt.subplots(2, 2, figsize=(15, 14.6), constrained_layout=True)
for col, name in enumerate(("LOCAL_FNL", "Gaussian")):
    for row, (lo, hi) in enumerate(((0.0, L), ZOOM)):
        a = axs[row, col]
        im = a.imshow(maps[name].T, origin="lower", extent=(0, L, 0, L), cmap="RdBu_r", vmin=-3, vmax=3, interpolation="nearest")
        a.scatter(ph[:, 0], ph[:, 1], s=14 if row == 0 else 60, facecolor="none", edgecolor="k", lw=1.0 if row == 0 else 1.6,
                  label=f"Tomo's z = 13.9 halos in the slab ({len(ph)})")
        a.set_xlim(lo, hi); a.set_ylim(lo, hi)
        a.set_xlabel("x [Mpc/$h$]"); a.set_ylabel("y [Mpc/$h$]")
        v = maps[name + "_v"]
        a.set_title(f"{name} noise{'' if row == 0 else ', zoom'}: halos at mean {v.mean():+.2f}$\\sigma$, {np.mean(v > 0):.0%} on overdensities",
                    fontsize=13)
        if row == 0 and col == 0:
            a.legend(loc="upper right", fontsize=10, framealpha=0.9)
        if row == 0:
            for s in (ZOOM[0], ZOOM[1]):
                a.plot([ZOOM[0], ZOOM[1]], [s, s], color="0.3", lw=0.8); a.plot([s, s], [ZOOM[0], ZOOM[1]], color="0.3", lw=0.8)
cb = fig.colorbar(im, ax=axs, shrink=0.6, pad=0.01)
cb.set_label(rf"predicted initial density, $\delta_R/\sigma$ (Gaussian smoothing $R = {R:.0f}$ Mpc/$h$, averaged over the slab)")
fig.suptitle(f"BigUchuu predicted initial density, slab {Z0:.0f} $\\leq$ z < {Z0 + DZ:.0f} Mpc/$h$, with Tomo's z = 13.9 Rockstar halos",
             fontsize=15)
fig.savefig(OUT + ".png", dpi=110)
print(f"wrote {OUT}.png")
