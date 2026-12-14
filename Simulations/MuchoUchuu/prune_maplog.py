#!/usr/bin/env python3
"""Prune AbacusAurora's MapLog nodes that would share a time step with an external simulation's snapshot.

Abacus records at most one MapLog node per step and does not shorten steps to land on them (proepi.cpp: the loop over
MapLogRedshifts, ordered high z -> low z, takes the first node crossed), so two nodes within one step lose one. Rule: drop an
AbacusAurora node if it lies within one step (the local maximum step Delta ln a of the MuchoUchuu 1500^3 run, job 9153945, a Large-class
box; Base-class boxes take smaller steps) of an external snapshot. Time slices take precedence over MapLog nodes in their step, but they
add an epoch themselves, so they do not lose information.

  prune_maplog.py <external snapshot list> [--check]
"""
import glob, os, re, sys
import numpy as np

O = "/flare/Abacus/helenshao/AbacusAurora_MuchoUchuu_N1500"
base = [float(x) for x in re.search(r"^MapLogRedshifts\s*=\s*\[([^\]]*)\]",
                                    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "base.def")).read(),
                                    re.M).group(1).split(",")]
ext_file = sys.argv[1]
ext = sorted({round(float(l.split()[1]), 4) for l in open(ext_file) if l.strip() and not l.startswith("#")})
slices = [0.1, 0.3, 0.5, 0.8, 1.1, 1.4, 2.0, 2.35, 3.0, 3.5, 4.0]

# step history of the 1500^3 run: scale factor at each step
zs = []
for f in sorted(glob.glob(f"{O}/log/step*/step*.state")):
    zs.append(float(re.search(r"^\s*Redshift\s*=\s*(\S+)", open(f).read(), re.M).group(1)))
a_steps = np.array(sorted(1 / (1 + np.array(zs))))
dlna = np.diff(np.log(a_steps))
amid = np.sqrt(a_steps[1:] * a_steps[:-1])


def max_step(lna, window=0.15):
    m = np.abs(np.log(amid) - lna) < window
    return dlna[m].max() if m.any() else dlna.max()


def emulate(nodes):
    """Which nodes get recorded, given the 1500^3 step history (one per step, first crossed in high-z order)."""
    order = sorted(nodes, reverse=True)
    a_nodes = [1 / (1 + z) for z in order]
    rec, last = set(), None
    for a0, a1 in zip(a_steps[:-1], a_steps[1:]):
        if any(a0 < 1 / (1 + s) <= a1 for s in slices):
            continue                                  # subsample output takes precedence in this step
        for i, an in enumerate(a_nodes):
            if a0 < an <= a1 and i != last:
                rec.add(order[i]); last = i
                break
    return rec


union = sorted(set(round(z, 4) for z in base + ext))
if "--check" in sys.argv:
    rec = emulate(union)
    lost = [z for z in union if z not in rec and z not in slices]
    print(f"emulated with the unpruned union ({len(union)} nodes): recorded {len(rec)}, lost (excluding time slices): {sorted(lost, reverse=True)}")

drop = []
for zb in base:
    zb = round(zb, 4)
    if zb in ext:
        continue
    lnb = np.log(1 / (1 + zb))
    d = min(abs(lnb - np.log(1 / (1 + ze))) for ze in ext)
    if d <= max_step(lnb):
        drop.append(zb)
pruned = sorted(z for z in union if z not in drop)
rec = emulate(pruned)
ext_lost = [z for z in ext if z not in rec and z not in slices]
print(f"dropped {len(drop)} AbacusAurora nodes: {sorted(drop, reverse=True)}")
print(f"pruned list: {len(pruned)} nodes; emulated: all {len(ext)} external snapshots recorded? {not ext_lost} {ext_lost if ext_lost else ''}")
close = [(a, b) for a, b in zip(ext, ext[1:]) if abs(np.log((1 + b) / (1 + a))) <= max_step(np.log(1 / (1 + a)))]
print(f"external snapshot pairs within one step of each other: {close}")
print("MapLogRedshifts = [" + ", ".join(f"{z:g}" for z in pruned) + "]")
