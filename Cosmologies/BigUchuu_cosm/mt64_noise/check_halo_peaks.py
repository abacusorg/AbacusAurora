#!/usr/bin/env python3
"""Object-by-object test of BigUchuu's white noise against Tomo Ishiyama's z = 13.9 Rockstar halos (out_1.rockstar).

Halos this rare (6561 in (4 Gpc/h)^3) must sit on high peaks of the initial density field. For each noise set (LOCAL_FNL convention and
Gaussian convention, both N0 = 14580 slab sets from mt64_noise_slabs), the linear field is built on an M^3 grid from all modes
|f| < M/2 (k < pi M / L), delta_R(k) = W(k) sqrt(P(k)) exp(-k^2 R^2 / 2), and nu = delta_R / sigma_R is interpolated (trilinear) at each
halo position, in BigUchuu's [0, L) frame with 2LPTic grid (i, j, k) = (x, y, z) (the identity frame of check_phase_convention_density.py).
Random positions give the null distribution. A correct field puts the halos at nu >> 0; a wrong one gives the random distribution.

It also reports the large-scale cross-correlation r(k) of the halo counts with the linear field and the ceiling Poisson shot noise allows,
r_max(k) = sqrt(B^2 P / (B^2 P + 1/n)), B = sum P_hm / sum P_mm over k < 0.1 h/Mpc: a field with exactly the right phases reaches r_max,
however small it is.

  python check_halo_peaks.py <catalog> <fnl stem> <gauss stem> <N0> <power file> <L> <M> <out prefix>
"""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

CAT, FNL, GAU, N0, PK, L, M, OUT = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], float(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
h = M // 2
rng = np.random.default_rng(1)
lines = []
def say(s=""):
    print(s, flush=True); lines.append(s)

f = np.r_[0:h, -h + 1:0]                    # signed modes |f| < M/2 (index M/2 left zero)
src, dst = f % N0, f % M

def read_slab(stem, j):
    a = np.memmap(f"{stem}_y.{j}", np.float32, "r", shape=(N0, N0, 2))
    s = np.asarray(a[src][:, src])          # [i, k, re/im]
    return j, s[..., 0] + 1j * s[..., 1]

def load(stem):
    """A[i, k, j] for j = 0..M/2 (half-spectrum along 2LPTic j), FFT-ordered in i and k."""
    A = np.zeros((M, M, h + 1), np.complex64)
    with ThreadPoolExecutor(16) as ex:
        for j, s in ex.map(lambda j: read_slab(stem, j), range(h)):
            A[np.ix_(dst, dst, [j])] = s[..., None]
    return A

kf = 2 * np.pi / L
ki = np.fft.fftfreq(M, 1.0 / M) * kf
kj = np.arange(h + 1) * kf
K = np.sqrt(ki[:, None, None] ** 2 + ki[None, :, None] ** 2 + kj[None, None, :] ** 2)   # axes (i, k, j)
kp, pp = np.loadtxt(PK, unpack=True)
sqP = np.zeros_like(K)
sqP[K > 0] = np.sqrt(np.exp(np.interp(np.log(K[K > 0]), np.log(kp), np.log(pp))))

pos = np.loadtxt(CAT, usecols=(8, 9, 10), comments="#") % L
nh = len(pos)
rnd = rng.uniform(0, L, (20 * nh, 3))
say(f"{nh} halos from {CAT}; field from modes |f| < {h} (k < {h * kf:.3f} h/Mpc) on {M}^3 cells of {L / M:.2f} Mpc/h")

def interp(field, p):
    """Trilinear interpolation of a periodic field[x, y, z] with sample n at x = n L / M."""
    u = p / L * M
    i0 = np.floor(u).astype(int); w = u - i0
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wt = (w[:, 0] if dx else 1 - w[:, 0]) * (w[:, 1] if dy else 1 - w[:, 1]) * (w[:, 2] if dz else 1 - w[:, 2])
                out = out + wt * field[(i0[:, 0] + dx) % M, (i0[:, 1] + dy) % M, (i0[:, 2] + dz) % M]
    return out

# halo count field (CIC) in the same half-spectrum layout, for r(k)
def cic_grid(p):
    g = np.zeros((M, M, M))
    u = p / L * M; i0 = np.floor(u).astype(int); w = u - i0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wt = (w[:, 0] if dx else 1 - w[:, 0]) * (w[:, 1] if dy else 1 - w[:, 1]) * (w[:, 2] if dz else 1 - w[:, 2])
                np.add.at(g, ((i0[:, 0] + dx) % M, (i0[:, 1] + dy) % M, (i0[:, 2] + dz) % M), wt)
    d = g / g.mean() - 1                                 # [x, y, z]
    return np.fft.rfftn(np.transpose(d, (0, 2, 1))) / M**3   # axes (i, k, j), half along j

Dh = cic_grid(pos)
kmax_r = 0.1
edges = np.arange(0, kmax_r + 1e-9, 0.01)
mult = np.where((np.arange(h + 1) == 0) | (np.arange(h + 1) == h), 1.0, 2.0)[None, None, :] * np.ones_like(K)  # half-spectrum weights
use = (K > 0) & (K < kmax_r)
V = L**3

results = {}
for name, stem in (("fNL", FNL), ("Gauss", GAU)):
    A = load(stem)
    say(f"\n{name} noise {stem}_y.*: mean |W|^2 over loaded modes = {np.mean(np.abs(A[K > 0]) ** 2):.4f}")
    Dm = A * sqP                                          # linear field, arbitrary normalisation (cancels in r and nu)
    # r(k) and shot-noise ceiling
    Phm = (np.conj(Dh) * Dm).real * V; Pmm = np.abs(Dm) ** 2 * V; Phh = np.abs(Dh) ** 2 * V
    B = np.sum((mult * Phm)[use]) / np.sum((mult * Pmm)[use])
    say(f"  k (h/Mpc)    r_meas     r_max (shot-noise ceiling, 1/n = {V / nh:.3g} (Mpc/h)^3)   P_hh - 1/n  vs  B^2 P_mm")
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (K >= lo) & (K < hi) & (K > 0)
        w = mult[m]
        r = np.sum(w * Phm[m]) / np.sqrt(np.sum(w * Phh[m]) * np.sum(w * Pmm[m]))
        b2P = B**2 * np.sum(w * Pmm[m]) / np.sum(w)
        rmax = np.sqrt(b2P / (b2P + V / nh))
        excess = np.sum(w * Phh[m]) / np.sum(w) - V / nh
        rows.append((0.5 * (lo + hi), r, rmax, np.sum(w)))
        say(f"  {0.5 * (lo + hi):.3f}      {r:+.4f}    {rmax:.4f}                                        {excess:9.3g}  vs  {b2P:9.3g}")
    rall = np.sum((mult * Phm)[use]) / np.sqrt(np.sum((mult * Phh)[use]) * np.sum((mult * Pmm)[use]))
    sB = np.sum((mult * B**2 * Pmm)[use])
    say(f"  all k < {kmax_r}: r = {rall:+.4f}, B = {B:.4g}, shot-noise ceiling {np.sqrt(sB / (sB + V / nh * np.sum(mult[use]))):.4f}")
    # peaks at halo positions
    res = {"rk": rows}
    for R in (5.0, 10.0, 20.0):
        d = np.fft.irfftn(Dm * np.exp(-0.5 * (K * R) ** 2), s=(M, M, M))   # axes (i, k, j) -> (x, z, y)
        d = np.transpose(d, (0, 2, 1))                     # [x, y, z]
        nu_h = interp(d, pos) / d.std(); nu_r = interp(d, rnd) / d.std()
        sig = nu_r.std() / np.sqrt(nh)
        say(f"  R = {R:4.1f} Mpc/h: halos mean nu = {nu_h.mean():+.3f} ({nu_h.mean() / sig:+.1f} sigma of the random mean), "
            f"median {np.median(nu_h):+.3f}, fraction nu > 0: {np.mean(nu_h > 0):.3f}, nu > 2: {np.mean(nu_h > 2):.3f}  |  "
            f"random: mean {nu_r.mean():+.3f}, fraction nu > 0: {np.mean(nu_r > 0):.3f}, nu > 2: {np.mean(nu_r > 2):.4f}")
        res[R] = (nu_h, nu_r)
        del d
    results[name] = res
    del A, Dm

np.savez(OUT + ".npz", **{f"{n}_{R}_{t}": results[n][R][i] for n in results for R in (5.0, 10.0, 20.0) for i, t in enumerate(("halo", "rand"))},
         **{f"{n}_rk": np.array(results[n]["rk"]) for n in results})
open(OUT + ".txt", "w").write("\n".join(lines) + "\n")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
bins = np.linspace(-5, 6, 89)
for a, R in zip(ax[:2], (5.0, 10.0)):
    a.hist(results["fNL"][R][1], bins, density=True, histtype="step", color="0.5", lw=2, label="random positions")
    a.hist(results["fNL"][R][0], bins, density=True, histtype="step", color="C3", lw=2,
           label=f"halos, LOCAL_FNL noise (mean {results['fNL'][R][0].mean():+.2f})")
    a.hist(results["Gauss"][R][0], bins, density=True, histtype="step", color="C0", lw=2, ls="--",
           label=f"halos, Gaussian noise (mean {results['Gauss'][R][0].mean():+.2f})")
    a.set_xlabel(rf"$\nu = \delta_R/\sigma_R$ at halo position, Gaussian smoothing $R = {R:.0f}$ Mpc/$h$"); a.set_ylabel("PDF")
    a.legend(fontsize=8, loc="upper left")
for n, c in (("fNL", "C3"), ("Gauss", "C0")):
    rk = np.array(results[n]["rk"])
    ax[2].plot(rk[:, 0], rk[:, 1], "o-", color=c, label=f"r measured, {n} noise")
rk = np.array(results["fNL"]["rk"])
ax[2].plot(rk[:, 0], rk[:, 2], "k--", label="shot-noise ceiling (perfect phases)")
ax[2].axhline(0, color="0.7", lw=0.8)
ax[2].set_xlabel(r"$k$ [$h$/Mpc]"); ax[2].set_ylabel(r"$r(k)$, halo counts $\times$ linear field"); ax[2].legend(fontsize=8)
fig.suptitle(f"BigUchuu: Tomo's {nh} z = 13.9 Rockstar halos vs the initial density field from each noise convention")
fig.tight_layout(); fig.savefig(OUT + ".png", dpi=130)
say(f"\nwrote {OUT}.png, .txt, .npz")
