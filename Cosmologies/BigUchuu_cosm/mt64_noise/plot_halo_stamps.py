#!/usr/bin/env python3
"""Cutouts of BigUchuu's predicted initial density field centred on Tomo Ishiyama's z = 13.9 Rockstar halos, for each noise convention.

The linear field delta_R(k) = W(k) sqrt(P(k)) exp(-k^2 R^2 / 2) is built on an M^3 grid from all modes |f| < M/2 of the noise slabs (as in
check_halo_peaks.py; BigUchuu's [0, L) frame, 2LPTic grid (i, j, k) = (x, y, z)) and normalised to its standard deviation. For each halo,
the x-y plane through its cell is cut out, +-H cells around it. Columns: the average cutout over all halos, then a gallery of the most
massive halos (unselected otherwise), and the average over as many random positions for reference.

  python plot_halo_stamps.py <catalog> <fnl stem> <gauss stem> <N0> <power file> <L> <M> <R> <H> <out prefix>
"""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

CAT, FNL, GAU, N0, PK, L, M, R, H, OUT = (sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], float(sys.argv[6]),
                                          int(sys.argv[7]), float(sys.argv[8]), int(sys.argv[9]), sys.argv[10])
h = M // 2
f = np.r_[0:h, -h + 1:0]
src, dst = f % N0, f % M

def read_slab(stem, j):
    a = np.memmap(f"{stem}_y.{j}", np.float32, "r", shape=(N0, N0, 2))
    s = np.asarray(a[src][:, src])
    return j, s[..., 0] + 1j * s[..., 1]

def load(stem):
    A = np.zeros((M, M, h + 1), np.complex64)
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

cat = np.loadtxt(CAT, usecols=(2, 8, 9, 10), comments="#")
mass, pos = cat[:, 0], cat[:, 1:] % L
order = np.argsort(-mass)
ih = np.rint(pos / L * M).astype(int) % M               # nearest field sample (sample n at x = n L / M)
rng = np.random.default_rng(2)
ir = rng.integers(0, M, (len(pos), 3))
off = np.arange(-H, H + 1)
NG = 12                                                 # gallery: the NG most massive halos

def cutouts(d, idx):
    return d[(idx[:, 0, None, None] + off[None, :, None]) % M, (idx[:, 1, None, None] + off[None, None, :]) % M, idx[:, 2, None, None]]

out = {}
for name, stem in (("LOCAL_FNL", FNL), ("Gaussian", GAU)):
    d = np.fft.irfftn(load(stem) * filt, s=(M, M, M), axes=(0, 1, 2))
    d = np.ascontiguousarray(np.transpose(d, (0, 2, 1)), dtype=np.float32)   # [x, y, z]
    d /= d.std()
    st = cutouts(d, ih)
    out[name] = dict(mean=st.mean(0), rand=cutouts(d, ir).mean(0), gal=st[order[:NG]], centre=st[:, H, H])
    print(f"{name}: halo-centred mean nu = {st[:, H, H].mean():+.2f}, fraction > 0 = {np.mean(st[:, H, H] > 0):.3f}; "
          f"stack peak {out[name]['mean'][H, H]:+.2f}, random stack centre {out[name]['rand'][H, H]:+.3f}")
    del d

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ext = (-(H + 0.5) * L / M, (H + 0.5) * L / M) * 2
ncol = 2 + NG // 2
fig = plt.figure(figsize=(2.3 * ncol + 1.2, 2.45 * 4 + 0.9))
gs = fig.add_gridspec(4, ncol + 1, width_ratios=[1] * ncol + [0.08], wspace=0.08, hspace=0.32)
for r0, name in ((0, "LOCAL_FNL"), (2, "Gaussian")):
    o = out[name]
    a =fig.add_subplot(gs[r0, 0]); im = a.imshow(o["mean"].T, origin="lower", extent=ext, cmap="RdBu_r", vmin=-3, vmax=3)
    a.set_title(f"mean, all {len(pos)} halos", fontsize=9)
    a = fig.add_subplot(gs[r0 + 1, 0]); a.imshow(o["rand"].T, origin="lower", extent=ext, cmap="RdBu_r", vmin=-3, vmax=3)
    a.set_title("mean, random points", fontsize=9)
    a = fig.add_subplot(gs[r0:r0 + 2, 1]); a.axis("off")
    a.text(0.5, 0.5, f"{name}\nnoise\n\nhalo centres:\nmean $\\nu$ = {o['centre'].mean():+.2f}\n{np.mean(o['centre'] > 0):.0%} at $\\nu$ > 0",
           ha="center", va="center", fontsize=12, transform=a.transAxes)
    for g in range(NG):
        a = fig.add_subplot(gs[r0 + g // (NG // 2), 2 + g % (NG // 2)])
        a.imshow(o["gal"][g].T, origin="lower", extent=ext, cmap="RdBu_r", vmin=-3, vmax=3)
        a.plot(0, 0, "+", color="k", ms=9, mew=1.5)
        a.set_title(f"#{g + 1}: {mass[order[g]]:.2g} M$_\\odot/h$", fontsize=9)
    for a in fig.axes:
        a.set_xticks([]); a.set_yticks([])
cax = fig.add_subplot(gs[:, ncol])
cb = fig.colorbar(im, cax=cax); cb.set_label(rf"predicted initial density $\delta_R/\sigma$ ($R = {R:.0f}$ Mpc/$h$)")
fig.suptitle(f"BigUchuu predicted initial density around Tomo's z = 13.9 halos (+ = halo; cutouts {2 * H + 1} cells = "
             f"{(2 * H + 1) * L / M:.0f} Mpc/$h$ across, x-y plane through the halo)", fontsize=13)
fig.savefig(OUT + ".png", dpi=110, bbox_inches="tight")
print(f"wrote {OUT}.png")
