#!/usr/bin/env python3
"""Check N-GenIC nesting between two noise sets from mt64_noise_slabs: slab y of the small set (N0 = n) must equal slab y of the
large set (N0 = N) on every mode with |f_x|, |f_z| < n/2, and be zero at index n/2.  Slabs are N0 x N0 (re, im) float32 pairs,
signed f stored at f (f >= 0) or f + N0 (f < 0).
  python compare_nested_slabs.py <small stem> n <large stem> N [y ...]"""
import sys
import numpy as np

small, n, large, N = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
ys = [int(y) for y in sys.argv[5:]] or [0, 1, 2, 17, 500, 1499, n // 2 - 1]
h = n // 2
f = np.r_[0:h, -h + 1:0]                       # signed modes |f| < n/2
ism, ilg = f % n, f % N
ok = True
for y in ys:
    a = np.fromfile(f"{small}_y.{y}", np.float32).reshape(n, n, 2)
    b = np.fromfile(f"{large}_y.{y}", np.float32).reshape(N, N, 2)
    sa, sb = a[np.ix_(ism, ism)], b[np.ix_(ilg, ilg)]
    d = np.abs(sa - sb).max()
    nyq = max(np.abs(a[h]).max(), np.abs(a[:, h]).max())
    nz = np.count_nonzero(sa)
    good = d == 0 and nyq == 0 and nz > 0
    ok &= good
    print(f"y={y:5d}: max|small - large| = {d:.3g} over {sa.shape[0]}^2 modes ({nz} nonzero floats), max at index n/2 = {nyq:.3g}  {'OK' if good else 'FAIL'}")
print("ALL OK" if ok else "MISMATCH")
sys.exit(0 if ok else 1)
