#!/usr/bin/env python3
"""Plot r(k) between BigUchuu's Rockstar halos and (a) Abacus runs' early density fields, (b) the mt64 noise prediction.

r(k) = sum conj(delta_X) delta_h / sqrt(sum |delta_X|^2 sum |delta_h|^2) over modes in a |k| bin (real for real fields), all fields
CIC-assigned to 256^3 in BigUchuu's [0, L) frame (Abacus positions + L/2), identity frame. The grey band is +-2 sigma for uncorrelated
fields (sigma = 1/sqrt(number of modes in the bin, counting k and -k)). Writes <out>.png and <out>.txt.

  plot_r_vs_k_halos.py <out stem> <rockstar catalog> <L> <cube> <H> <power file> <label>=<Abacus slice dir> [...]
"""
import sys, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from abacusnbody.data.read_abacus import read_asdf

OUT, CAT, L, CUBE, H, PK = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], int(sys.argv[5]), sys.argv[6]
RUNS = [a.split("=", 1) for a in sys.argv[7:]]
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


def fourier(grid):
    return np.fft.fftn(grid.reshape(M, M, M) / grid.mean() - 1)


ks = np.r_[-H + 1:H]
K = np.stack(np.meshgrid(ks, ks, ks, indexing="ij"))
kint = np.sqrt((K**2).sum(0))
sel = lambda F: F[K[0] % M, K[1] % M, K[2] % M]

gh = np.zeros(M**3)
xyz = np.loadtxt(CAT, usecols=(8, 9, 10), comments="#") % L
cic(xyz, gh)
halo = sel(fourier(gh))

fields = {}
for label, sl in RUNS:
    g = np.zeros(M**3)
    n = 0
    for fn in sorted(glob.glob(f"{sl}/**/*.asdf", recursive=True)):
        p = np.asarray(read_asdf(fn, load=("pos",))["pos"], np.float64)
        cic((p + L / 2) % L, g)
        n += len(p)
    print(f"{label}: {sl}, {n} particles")
    fields[label] = sel(fourier(g))
# noise prediction in the LOCAL_FNL convention: -i s(k) W sqrt(P), cube axes = 2LPTic (i, j, k) = BigUchuu (x, y, z)
n = 2 * H - 1
W = np.fromfile(CUBE, np.complex128).reshape(n, n, n)
s_half = np.where(K[2] != 0, np.sign(K[2]), np.where(K[0] != 0, np.sign(K[0]), np.sign(K[1])))
pk = np.loadtxt(PK)
amp = np.sqrt(np.exp(np.interp(np.log(np.maximum(kint * 2 * np.pi / L, 1e-6)), np.log(pk[:, 0]), np.log(pk[:, 1]))))
pred = -1j * s_half * W * amp

edges = np.unique(np.round(np.geomspace(1, H - 0.5, 17), 2))
kc, nm = [], []
rows = {lab: [] for lab in list(fields) + ["noise prediction (LOCAL_FNL)"]}
for lo, hi in zip(edges[:-1], edges[1:]):
    m = (kint >= lo) & (kint < hi)
    kc.append(np.sqrt(lo * hi) * 2 * np.pi / L)
    nm.append(m.sum())
    for lab, F in list(fields.items()) + [("noise prediction (LOCAL_FNL)", pred)]:
        rows[lab].append((np.sum(np.conj(F[m]) * halo[m]) / np.sqrt(np.sum(np.abs(F[m])**2) * np.sum(np.abs(halo[m])**2))).real)
kc, nm = np.array(kc), np.array(nm)
sig = 1 / np.sqrt(nm)
m_all = (kint > 0) & (kint < H - 0.5)
tot = {lab: (np.sum(np.conj(F[m_all]) * halo[m_all]) / np.sqrt(np.sum(np.abs(F[m_all])**2) * np.sum(np.abs(halo[m_all])**2))).real
       for lab, F in list(fields.items()) + [("noise prediction (LOCAL_FNL)", pred)]}
sig_all = 1 / np.sqrt(m_all.sum())

with open(OUT + ".txt", "w") as f:
    f.write(f"# r(k) with {CAT} ({len(xyz)} halos), L = {L:g}, identity frame; null sigma = 1/sqrt(modes)\n")
    f.write("# k_center[h/Mpc] modes sigma " + " ".join(f'"{lab}"' for lab in rows) + "\n")
    for i in range(len(kc)):
        f.write(f"{kc[i]:.5f} {nm[i]} {sig[i]:.5f} " + " ".join(f"{rows[lab][i]:+.5f}" for lab in rows) + "\n")
    f.write("# all modes 0 < |k_int| < %.1f (sigma %.5f): " % (H - 0.5, sig_all) + ", ".join(f"{lab}: {v:+.5f} ({v / sig_all:+.1f} sigma)" for lab, v in tot.items()) + "\n")
print(open(OUT + ".txt").read())

ink, ink2, grid_c = "#191919", "#666666", "#e6e6e6"
colors = ["#257de0", "#f47230"]          # categorical slots 1, 2 (reference palette, light mode)
fig, ax = plt.subplots(figsize=(8.5, 5.2), dpi=150)
ax.fill_between(kc, -2 * sig, 2 * sig, color="#d9d9d9", lw=0, label="±2σ, uncorrelated fields")
ax.axhline(0, color=ink2, lw=0.8)
for (lab, _), c in zip(fields.items(), colors):
    ax.plot(kc, rows[lab], color=c, lw=2, marker="o", ms=5, label=f"{lab}  (all modes r = {tot[lab]:+.4f}, {tot[lab] / sig_all:+.0f}σ)")
lab = "noise prediction (LOCAL_FNL)"
ax.plot(kc, rows[lab], color=ink, lw=1.2, ls="--", label=f"{lab}  (r = {tot[lab]:+.4f})")
ax.set_xscale("log")
ax.set_xlabel("k  [h/Mpc]", color=ink)
ax.set_ylabel("r(k) with BigUchuu halos (z = 13.9)", color=ink)
ax.set_title(f"Cross-correlation with Tomo's BigUchuu Rockstar halos ({len(xyz)} halos, 256³ CIC, identity frame)", color=ink, fontsize=10)
ax.grid(True, which="both", color=grid_c, lw=0.6)
ax.tick_params(colors=ink2)
for sp in ax.spines.values():
    sp.set_color(grid_c)
ax.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(OUT + ".png")
print("wrote", OUT + ".png")
