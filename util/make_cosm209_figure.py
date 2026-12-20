"""Figure for abacus_cosm209: CLASS c000 vs the no-wiggle CLASS_power, computed from the two files.
Run after make_cosm209.py.  Needs eh98.py (same directory).  Writes ../Cosmologies/abacus_cosm209/nowiggle_cosm209.png."""
import os
import numpy as np
from scipy.interpolate import CubicSpline
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from eh98 import EH98

cdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Cosmologies') + '/'
k, P = np.loadtxt(cdir + 'abacus_cosm000/CLASS_power', unpack=True)
_, Pnw = np.loadtxt(cdir + 'abacus_cosm209/CLASS_power', unpack=True)
knots = np.array([30., 90., 150., 210.])

r = np.arange(1., 260.01, 0.5)
sigma, dlk = 0.1, 5e-5
lk = np.arange(np.log(1e-5), np.log(6. / sigma), dlk)
kf = np.exp(lk)


def xi_of(Pk):
    w = kf**3 * np.exp(CubicSpline(np.log(k), np.log(Pk))(lk)) * np.exp(-(kf * sigma)**2) / (2 * np.pi**2) * dlk
    out = np.empty_like(r)
    for i in range(0, len(r), 40):
        out[i:i + 40] = np.sinc(np.outer(r[i:i + 40], kf) / np.pi) @ w
    return out


f, fnw = r**2 * xi_of(P), r**2 * xi_of(Pnw)

h, ns = 0.6736, 0.9649
omcb = 0.02237 + 0.12
eh = EH98(omcb / h**2, 0.02237 / omcb, h, 2.7255)
nw_, zero_ = k**ns * eh.nowiggle(k)**2, k**ns * eh.zerobaryon(k)**2
sel = (k > 1e-3) & (k < 4e-3)
A = np.median(P[sel] / nw_[sel])
Peh_nw, Peh_zero = A * nw_, A * zero_

c1, c2 = '#257de0', '#f47230'
grey, ink2 = '#8a8a8a', '#666666'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'xtick.color': ink2, 'ytick.color': ink2,
                     'axes.grid': True, 'grid.color': '#eeeeee', 'grid.linewidth': 0.8, 'lines.linewidth': 1.6,
                     'legend.frameon': False, 'axes.spines.top': False, 'axes.spines.right': False})
fig = plt.figure(figsize=(11, 11))
gs = fig.add_gridspec(3, 3, width_ratios=[2, 1, 1])
a = fig.add_subplot(gs[0, 0]); z1 = fig.add_subplot(gs[0, 1]); z2 = fig.add_subplot(gs[0, 2])
bx = fig.add_subplot(gs[1, :]); cx = fig.add_subplot(gs[2, :])
kv = np.interp(knots, r, fnw)
for ax in (a, z1, z2):
    ax.axvspan(30, 210, color='#f6f6f6', zorder=0)
    ax.plot(r, f, color=c2, label='cosm000 (CLASS)')
    ax.plot(r, fnw, color=c1, label='cosm209 (no-wiggle)')
    ax.plot(knots, kv, 'o', color=c1, ms=5, label='spline knots')
a.set_xlim(0, 260); a.set_ylim(-4, 15); a.set_xlabel('r  [Mpc/h]'); a.set_ylabel('r² ξ(r)  [(Mpc/h)²]')
a.legend(loc='upper right', fontsize=9)
a.set_title('Correlation function, z=1 (shaded: spline window 30–210 Mpc/h)', fontsize=10)
z1.set_xlim(15, 60); z1.set_ylim(6, 14); z1.set_xlabel('r  [Mpc/h]'); z1.set_title('inner end', fontsize=10)
z2.set_xlim(140, 250); z2.set_ylim(-2.9, -1.6); z2.set_xlabel('r  [Mpc/h]'); z2.set_title('outer end', fontsize=10)
s = (k >= 1e-3) & (k <= 2)
bx.axhline(0, color=grey, lw=0.8)
bx.plot(k[s], P[s] / Pnw[s] - 1, color=c1, label='P_cosm000 / P_cosm209 − 1')
bx.set_xscale('log'); bx.set_xlim(1e-3, 2); bx.set_ylim(-0.08, 0.08); bx.set_ylabel('P / P_nw − 1')
bx.set_xlabel('k  [h/Mpc]'); bx.legend(loc='upper left', fontsize=9)
bx.set_title('BAO removed: ratio of the two CLASS_power files', fontsize=10)
s = (k >= 1e-3) & (k <= 1)
cx.plot(k[s], Peh_nw[s] / Peh_zero[s], color='#c4c4c4', lw=1.2, label='EH98 no-wiggle (for comparison)')
cx.plot(k[s], P[s] / Peh_zero[s], color=c2, label='cosm000 (CLASS)')
cx.plot(k[s], Pnw[s] / Peh_zero[s], color=c1, label='cosm209 (no-wiggle)')
cx.set_xscale('log'); cx.set_xlim(1e-3, 1); cx.set_xlabel('k  [h/Mpc]'); cx.set_ylabel('P / P_EH98,zero-baryon')
cx.legend(loc='lower left', fontsize=9)
cx.set_title('Power spectra divided by the EH98 zero-baryon shape (same ω_cb h², normalized at k = 1–4×10⁻³)', fontsize=10)
fig.tight_layout()
fig.savefig(cdir + 'abacus_cosm209/nowiggle_cosm209.png', dpi=130)
print('max |r^2 xi_nw - r^2 xi| outside [30,210]: %.1e' % np.max(np.abs(fnw - f)[(r < 30) | (r > 210)]))
