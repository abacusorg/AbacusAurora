"""Make abacus_cosm209/CLASS_power: c000's CLASS P_cb(k, z=1) with the BAO removed in configuration space.

Method (see abacus_cosm209/README_nowiggle.md):
  f(r) = r^2 xi(r) from CLASS P(k).  On [30, 210] Mpc/h replace f by a clamped cubic spline with knots at
  30, 90, 150, 210: end values and slopes equal CLASS's; the two interior knot values solve
      int_30^210 (f_nw - f) dr = 0,   int_30^210 r^2 (f_nw - f) dr = 0
  (so P_nw - P = O(k^4) as k -> 0).  P_nw = P + 4 pi int r^2 (xi_nw - xi) j0(kr) dr on CLASS's own k grid,
  then rescaled by a constant so sigma_8 equals c000's exactly.

Usage (from anywhere; paths are relative to this file): python make_cosm209.py [--check] [--out DIR]
  --check : rerun with doubled xi damping and report the change (does not write).
"""
import argparse
import os
import numpy as np
from scipy.interpolate import CubicSpline

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, '../Cosmologies/abacus_cosm000/CLASS_power')
r_lo, r_hi = 30., 210.
knots = np.linspace(r_lo, r_hi, 4)            # 30, 90, 150, 210
dr = 0.02                                       # Mpc/h; pi/dr >> k_max = 63 h/Mpc, so the back-transform is not aliased


def xi_and_slope(k0, P0, sigma):
    """xi(r) on the window grid and d(r^2 xi)/dr at the two ends, from log-log cubic-spline P(k) with
    Gaussian damping exp(-k^2 sigma^2) for convergence."""
    lp = CubicSpline(np.log(k0), np.log(P0))
    dlk = 5e-5
    lk = np.arange(np.log(1e-5), np.log(min(k0[-1], 6. / sigma)), dlk)
    k = np.exp(lk)
    w = k**3 * np.exp(lp(lk)) * np.exp(-(k * sigma)**2) / (2 * np.pi**2) * dlk
    r = np.arange(r_lo, r_hi + dr / 2, dr)
    xi = np.empty_like(r)
    for i in range(0, len(r), 200):
        xi[i:i + 200] = np.sinc(np.outer(r[i:i + 200], k) / np.pi) @ w
    slopes = []
    for re in (r_lo, r_hi):
        x = k * re
        j0 = np.sin(x) / x
        j1 = np.sin(x) / x**2 - np.cos(x) / x
        xi_e, dxi_e = np.sum(w * j0), -np.sum(w * k * j1)
        slopes.append(2 * re * xi_e + re**2 * dxi_e)
    return r, xi, slopes


def nowiggle(r, xi, slopes):
    f = r**2 * xi
    trap = np.full_like(r, dr); trap[[0, -1]] = dr / 2
    mom = lambda g: np.array([np.sum(trap * g), np.sum(trap * r**2 * g)])
    spl = lambda v1, v2: CubicSpline(knots, [f[0], v1, v2, f[-1]], bc_type=((1, slopes[0]), (1, slopes[1])))(r)
    base = spl(0., 0.)
    B = np.column_stack([spl(1., 0.) - base, spl(0., 1.) - base])
    A = np.column_stack([mom(B[:, 0]), mom(B[:, 1])])
    v = np.linalg.solve(A, -mom(base - f))
    fnw = base + B @ v
    dxi = (fnw - f) / r**2
    return fnw, dxi, v, mom(fnw - f), trap


def back_transform(r, dxi, trap, k):
    out = np.empty_like(k)
    g = 4 * np.pi * trap * r**2 * dxi
    for i in range(0, len(k), 500):
        out[i:i + 500] = np.sinc(np.outer(k[i:i + 500], r) / np.pi) @ g
    return out


def sigma_R(k0, P0, R=8.0):
    lp = CubicSpline(np.log(k0), np.log(P0))
    lk = np.linspace(np.log(k0[0]), np.log(k0[-1]), 400001)
    k = np.exp(lk)
    x = k * R
    W = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    return np.sqrt(np.trapezoid(k**3 * np.exp(lp(lk)) * W**2, lk) / (2 * np.pi**2))


def build(sigma):
    k0, P0 = np.loadtxt(src, unpack=True)
    r, xi, slopes = xi_and_slope(k0, P0, sigma)
    fnw, dxi, v, m, trap = nowiggle(r, xi, slopes)
    dP = back_transform(r, dxi, trap, k0)
    return k0, P0, P0 + dP, r, xi, fnw, v, m


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--out', default=os.path.join(here, '../Cosmologies/abacus_cosm209'))
    a = ap.parse_args()
    k0, P0, Pnw, r, xi, fnw, v, m = build(0.1)
    if a.check:
        _, _, Pnw2, _, _, fnw2, v2, _ = build(0.05)
        print('damping 0.1 -> 0.05 Mpc/h: knot values %.4f %.4f -> %.4f %.4f; max |dP_nw/P_nw| = %.1e' %
              (*v, *v2, np.max(np.abs(Pnw2 / Pnw - 1))))
        raise SystemExit
    assert np.all(Pnw > 0)
    s0, s1 = sigma_R(k0, P0), sigma_R(k0, Pnw)
    scale = (s0 / s1)**2
    Pnw *= scale
    print('knot values (r^2 xi) at 90, 150: %.4f %.4f   [CLASS: %.4f %.4f]' %
          (*v, *np.interp(knots[1:3], r, r**2 * xi)))
    print('moment residuals: %.1e %.1e' % tuple(m))
    print('sigma8_cb(z=1): CLASS %.8f  raw no-wiggle %.8f  -> rescale P by %.10f' % (s0, s1, scale))
    print('after rescale: sigma8 %.8f' % sigma_R(k0, Pnw))
    for q in [1e-4, 1e-3, 0.005, 0.01, 0.02, 0.03, 0.045, 0.1, 0.5, 1, 5, 20, 60]:
        print('  k=%-7g P/P_nw-1 = %+.2e' % (q, np.interp(q, k0, P0 / Pnw) - 1))
    print('max |P/P_nw-1| for k>1: %.1e ; min P_nw = %.3e' % (np.max(np.abs(P0 / Pnw - 1)[k0 > 1]), Pnw.min()))
    os.makedirs(a.out, exist_ok=True)
    with open(src) as fsrc:
        class_header = [ln for ln in fsrc if ln.startswith('#')]
    with open(os.path.join(a.out, 'CLASS_power'), 'w') as fo:
        fo.write('# abacus_cosm209: no-wiggle version of abacus_cosm000/CLASS_power (P_cb, z=1).\n')
        fo.write('# BAO removed in xi(r) over 30-210 Mpc/h by a clamped cubic spline in r^2 xi (knots 30,90,150,210),\n')
        fo.write('# interior knots fixed by int (dr, r^2 dr) moments; sigma8 rescaled to equal cosm000 (factor %.10f).\n' % scale)
        fo.write('# Same k grid as cosm000.  Method: README_nowiggle.md in this directory.\n')
        fo.writelines(class_header)
        for kk_, pp in zip(k0, Pnw):
            fo.write('%25.12e%25.12e \n' % (kk_, pp))
    print('wrote', os.path.join(a.out, 'CLASS_power'))
