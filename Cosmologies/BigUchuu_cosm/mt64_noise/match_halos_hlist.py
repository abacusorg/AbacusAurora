#!/usr/bin/env python3
"""Halo-by-halo comparison of an AbacusAurora BigUchuu time slice with Tomo Ishiyama's BigUchuu Rockstar hosts (hlist snapshot), as in
the MuchoUchuu seed-53099 3456^3 comparison (AbacusAurora-run-mu53099/untracked/n3456: fof3456.py, replot_fof_figs.py, so_match.py).

FoF of the subsampled particles: b = 0.2 of the subsample's mean spacing; only particles in cells holding >= NMIN_CELL of them are linked,
cells sized so the mean is ~0.42 per cell and NMIN_CELL = 4 (rho/rho_mean >~ 9.5, as the 4 per 1 Mpc/h cell at MuchoUchuu 1500^3).
Groups with >= NMIN = 20 subsampled particles are kept, M = SUB m_p N_sub.

Tomo's hosts (pid = -1; x y z Mvir M200b vmax, from hosts_<snap>_M1e12.npy) are matched to the nearest FoF centre. If the phases are right,
massive hosts have a FoF halo within ~1 Mpc/h and similar mass; random positions give the chance rate. Figures:
  <out>_hmf.png    host halo mass functions (Tomo Mvir and M200b, our FoF)
  <out>_match.png  distance to the nearest FoF halo (hosts vs random points) and log mass ratio of matched pairs
  <out>_rank.png   fraction of the N most massive hosts with a FoF halo within 1 Mpc/h, vs N, and vs host mass
  <out>_slice.png  a slab with both catalogues overlaid

  python match_halos_hlist.py <subsample dir> <SUB> <NP^(1/3)> <L> <hosts.npy> <label z> <out prefix> [stride]
"""
import glob, sys, time
import numpy as np
from numba import njit
from scipy.spatial import cKDTree

SL, SUB, NP1, L, HOSTS, ZLAB, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6], sys.argv[7]
STRIDE = int(sys.argv[8]) if len(sys.argv) > 8 else 1          # test mode: every stride-th particle
OM, RHOC = 0.3111, 2.775e11
MP = L**3 * RHOC * OM / NP1**3
MEFF = SUB * STRIDE * MP
LL = 0.2 * L / NP1 * (SUB * STRIDE) ** (1 / 3)
NMIN, NMIN_CELL = 20, 4
RMATCH = 1.0
t0 = time.time()
def say(s):
    print(f"{s}  [{time.time() - t0:.0f} s]", flush=True)


@njit(cache=True)
def _wrap(p, boxL):
    for i in range(p.shape[0]):
        for a in range(3):
            x = p[i, a]
            if x >= boxL:
                x -= boxL
            elif x < 0:
                x += boxL
            if x >= boxL:
                x = 0.0
            p[i, a] = x


@njit(cache=True)
def _dense_mask(p, nc, boxL, nmin):
    cs = boxL / nc
    cnt = np.zeros(nc * nc * nc, np.int32)
    for i in range(p.shape[0]):
        ix = min(int(p[i, 0] / cs), nc - 1); iy = min(int(p[i, 1] / cs), nc - 1); iz = min(int(p[i, 2] / cs), nc - 1)
        cnt[(ix * nc + iy) * nc + iz] += 1
    m = np.empty(p.shape[0], np.bool_)
    for i in range(p.shape[0]):
        ix = min(int(p[i, 0] / cs), nc - 1); iy = min(int(p[i, 1] / cs), nc - 1); iz = min(int(p[i, 2] / cs), nc - 1)
        m[i] = cnt[(ix * nc + iy) * nc + iz] >= nmin
    return m


@njit(cache=True)
def _find(parent, i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


@njit(cache=True)
def fof(p, ll, boxL):
    """FoF of positions p (n, 3) in [0, boxL): the root index of every particle (as fof3456.py)."""
    n = p.shape[0]
    nc = int(boxL / ll)
    cs = boxL / nc
    cid = np.empty(n, np.int64)
    for i in range(n):
        cid[i] = (int(p[i, 0] / cs) % nc) * nc * nc + (int(p[i, 1] / cs) % nc) * nc + int(p[i, 2] / cs) % nc
    order = np.argsort(cid)
    cs_sorted = cid[order]
    q = p[order]
    nu = 1
    for i in range(1, n):
        if cs_sorted[i] != cs_sorted[i - 1]:
            nu += 1
    ust = np.empty(nu + 1, np.int64)
    ust[0] = 0
    u = 1
    for i in range(1, n):
        if cs_sorted[i] != cs_sorted[i - 1]:
            ust[u] = i
            u += 1
    ust[nu] = n
    ucell = np.empty(nu, np.int64)
    for u in range(nu):
        ucell[u] = cs_sorted[ust[u]]
    parent = np.arange(n)
    ll2 = ll * ll
    half = boxL / 2
    for u in range(nu):
        c = ucell[u]
        ix = c // (nc * nc); iy = (c // nc) % nc; iz = c % nc
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nid = ((ix + dx) % nc) * nc * nc + ((iy + dy) % nc) * nc + (iz + dz) % nc
                    if nid < c:
                        continue
                    k = np.searchsorted(ucell, nid)
                    if k >= nu or ucell[k] != nid:
                        continue
                    for i in range(ust[u], ust[u + 1]):
                        j0 = i + 1 if k == u else ust[k]
                        for j in range(j0, ust[k + 1]):
                            d2 = 0.0
                            for a in range(3):
                                d = q[i, a] - q[j, a]
                                if d > half:
                                    d -= boxL
                                elif d < -half:
                                    d += boxL
                                d2 += d * d
                            if d2 < ll2:
                                ri = _find(parent, i); rj = _find(parent, j)
                                if ri != rj:
                                    parent[max(ri, rj)] = min(ri, rj)
    root = np.empty(n, np.int64)
    for i in range(n):
        root[order[i]] = order[_find(parent, i)]
    return root


# ---- our FoF halos
from abacusnbody.data.read_abacus import read_asdf
files = sorted(glob.glob(f"{SL}/**/*.asdf", recursive=True))
ntot = 0
# cell size for the density cut: mean ~0.42 subsampled particles per cell (from the expected count, before reading)
nexp = NP1**3 / (SUB * STRIDE)
nc = int(round(L / (0.42 * L**3 / nexp) ** (1 / 3)))
cs = L / nc
say(f"{len(files)} files in {SL}; m_p = {MP:.3e}, subsampled m = {MEFF:.3e} Msun/h, ll = {LL:.4f} Mpc/h, density-cut cells {cs:.3f} Mpc/h "
    f"({nc}^3), >= {NMIN_CELL} per cell")
parts = []
for fn in files:
    p = np.array(np.asarray(read_asdf(fn, load=("pos",))["pos"], np.float32)[::STRIDE])
    p += np.float32(L / 2)
    _wrap(p, np.float32(L))
    parts.append(p)
    ntot += len(p)
pos = np.concatenate(parts); del parts
say(f"read {ntot} particles (expected {nexp:.4g})")
pos = pos[_dense_mask(pos, nc, np.float32(L), NMIN_CELL)]
say(f"{len(pos)} particles in dense cells")
root = fof(pos, LL, L)
u, inv, n = np.unique(root, return_inverse=True, return_counts=True)
del root
dd = pos - pos[u][inv]
dd = (dd + L / 2) % L - L / 2
cen = (pos[u].astype(np.float64) + np.stack([np.bincount(inv, dd[:, a]) for a in range(3)], 1) / n[:, None]) % L
del dd, inv, pos
big = n >= NMIN
fofh = np.c_[cen[big], MEFF * n[big]]
fofh = fofh[np.argsort(-fofh[:, 3])]
np.save(OUT + "_fof.npy", fofh)
if len(fofh) == 0:
    say("no FoF groups above the limit"); sys.exit(1)
say(f"FoF: {len(fofh)} groups with >= {NMIN} particles (M >= {NMIN * MEFF:.2e}); most massive {fofh[0, 3]:.3e}; "
    f">1e13: {(fofh[:, 3] > 1e13).sum()}, >1e14: {(fofh[:, 3] > 1e14).sum()}")

# ---- Tomo's hosts and matching
h = np.load(HOSTS)                      # x y z Mvir M200b vmax, sorted by Mvir
h[:, :3] %= L
tree = cKDTree(fofh[:, :3] % L, boxsize=L)
rng = np.random.default_rng(3)
MCUT = NMIN * MEFF                      # hosts above our FoF limit (the rank plot shows the trend with mass)
sel = h[:, 3] > MCUT
dist, j = tree.query(h[sel, :3])
rd, _ = tree.query(rng.uniform(0, L, (sel.sum(), 3)))
ok = dist < RMATCH
ratio = np.log10(fofh[j[ok], 3] / h[sel][ok, 3])
lines = [f"hosts with Mvir > {MCUT:.2e}: {sel.sum()}; with a FoF halo within {RMATCH} Mpc/h: {ok.mean():.3f} (random points: {(rd < RMATCH).mean():.4f}); "
         f"median distance {np.median(dist):.3f} (random {np.median(rd):.2f}) Mpc/h; matched log10(M_FoF / Mvir): median {np.median(ratio):+.3f}, "
         f"scatter {np.std(ratio):.3f} dex"]
for lo, hi in ((13, 13.5), (13.5, 14), (14, 14.5), (14.5, 16)):
    m = (np.log10(h[sel, 3]) >= lo) & (np.log10(h[sel, 3]) < hi)
    if m.sum():
        lines.append(f"  log10 Mvir {lo}-{hi}: {m.sum():6d} hosts, matched {ok[m].mean():.3f}, median log ratio {np.median(np.log10(fofh[j[m & ok], 3] / h[sel][m & ok, 3])) if (m & ok).sum() else np.nan:+.3f}")
for s in lines:
    say(s)
open(OUT + "_match.txt", "w").write("\n".join(lines) + "\n")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
V = L**3
# HMF
fig, ax = plt.subplots(figsize=(7.5, 5.5))
edges = np.logspace(12, 15.5, 36); mid = np.sqrt(edges[1:] * edges[:-1]); dlog = np.diff(np.log10(edges))
for arr, lab, st in ((h[:, 3], "Tomo Rockstar hosts, Mvir", "-"), (h[:, 4], "Tomo Rockstar hosts, M200b", "--"), (fofh[:, 3], f"AbacusAurora FoF (b = 0.2, >= {NMIN} particles)", "-")):
    c, _ = np.histogram(arr, edges); m = c > 0
    ax.loglog(mid[m], c[m] / V / dlog[m], st, lw=2, label=lab)
ax.axvline(NMIN * MEFF, color="0.5", lw=1, ls=":", label=f"FoF limit {NMIN * MEFF:.1e}")
ax.set_xlabel(r"M [M$_\odot/h$]"); ax.set_ylabel(r"dn/dlog$_{10}$M [($h$/Mpc)$^3$]"); ax.legend(fontsize=9)
ax.set_title(f"BigUchuu host halo mass function, z = {ZLAB}")
fig.tight_layout(); fig.savefig(OUT + "_hmf.png", dpi=120); plt.close(fig)
# distances and mass ratios
fig, ax = plt.subplots(1, 2, figsize=(14, 5.5))
b = np.logspace(-2.5, 2, 70)
ax[0].hist(dist, b, histtype="step", lw=2, color="C3", label=f"Tomo hosts, Mvir > {MCUT:.1e} ({sel.sum()})")
ax[0].hist(rd, b, histtype="step", lw=2, color="0.5", label="random points")
ax[0].axvline(RMATCH, color="k", ls=":"); ax[0].set_xscale("log")
ax[0].set_xlabel("distance to nearest AbacusAurora FoF halo [Mpc/$h$]"); ax[0].set_ylabel("count"); ax[0].legend(fontsize=9)
ax[0].set_title(f"{ok.mean():.0%} within {RMATCH} Mpc/$h$ (random {(rd < RMATCH).mean():.1%}); median {np.median(dist):.2f} vs {np.median(rd):.1f}")
ax[1].scatter(h[sel][ok, 3], fofh[j[ok], 3], s=3, alpha=0.3, color="C3")
xx = np.array([MCUT, h[sel, 3].max() * 1.5]); ax[1].loglog(xx, xx, "k--", lw=1)
ax[1].set_xlabel(r"Tomo host Mvir [M$_\odot/h$]"); ax[1].set_ylabel(r"matched AbacusAurora FoF mass [M$_\odot/h$]")
ax[1].set_title(f"{ok.sum()} matched: median log ratio {np.median(ratio):+.3f}, scatter {np.std(ratio):.3f} dex")
fig.suptitle(f"BigUchuu z = {ZLAB}: Tomo's Rockstar hosts vs AbacusAurora FoF halos"); fig.tight_layout(); fig.savefig(OUT + "_match.png", dpi=120); plt.close(fig)
# rank order
fig, ax = plt.subplots(figsize=(7.5, 5.5))
Ns = np.unique(np.logspace(0, np.log10(sel.sum()), 40).astype(int))
cum = np.cumsum(ok) / np.arange(1, len(ok) + 1)
ax.semilogx(Ns, cum[Ns - 1], "o-", color="C3", label="Tomo's N most massive hosts")
ax.axhline((rd < RMATCH).mean(), color="0.5", ls="--", label="random points")
ax.set_xlabel("N (most massive hosts by Mvir)"); ax.set_ylabel(f"fraction with a FoF halo within {RMATCH} Mpc/$h$"); ax.set_ylim(0, 1.02)
ax.legend(); ax.set_title(f"BigUchuu z = {ZLAB}"); fig.tight_layout(); fig.savefig(OUT + "_rank.png", dpi=120); plt.close(fig)
# slice: full box and a zoom, slab Z0 <= z < Z0 + DZ
Z0, DZ, ZOOM = 2000.0, 100.0, (1500.0, 2500.0)
hm = (h[:, 2] >= Z0) & (h[:, 2] < Z0 + DZ) & (h[:, 3] > MCUT)
fm = (fofh[:, 2] >= Z0) & (fofh[:, 2] < Z0 + DZ)
fig, axs = plt.subplots(1, 2, figsize=(16, 8))
for a, (lo, hi), big in zip(axs, ((0.0, L), ZOOM), (False, True)):
    a.scatter(fofh[fm, 0], fofh[fm, 1], s=(60 if big else 14), facecolor="none", edgecolor="C0", lw=1.2, label=f"AbacusAurora FoF, M > {NMIN * MEFF:.1e} ({fm.sum()})")
    a.scatter(h[hm, 0], h[hm, 1], s=(25 if big else 5), color="C3", marker="x", lw=1.2, label=f"Tomo Rockstar hosts, Mvir > {MCUT:.1e} ({hm.sum()})")
    a.set_xlim(lo, hi); a.set_ylim(lo, hi); a.set_aspect("equal"); a.set_xlabel("x [Mpc/$h$]"); a.set_ylabel("y [Mpc/$h$]")
    if not big:
        a.plot([ZOOM[0], ZOOM[1], ZOOM[1], ZOOM[0], ZOOM[0]], [ZOOM[0], ZOOM[0], ZOOM[1], ZOOM[1], ZOOM[0]], color="0.4", lw=0.8)
        a.legend(loc="upper right", fontsize=9, framealpha=0.95)
    a.set_title("full box" if not big else "zoom")
fig.suptitle(f"BigUchuu z = {ZLAB}: slab {Z0:g} <= z < {Z0 + DZ:g} Mpc/$h$ (circles: our FoF halos; crosses: Tomo's hosts)")
fig.tight_layout(); fig.savefig(OUT + "_slice.png", dpi=120); plt.close(fig)
say(f"wrote {OUT}_{{hmf,match,rank,slice}}.png, {OUT}_match.txt, {OUT}_fof.npy")
