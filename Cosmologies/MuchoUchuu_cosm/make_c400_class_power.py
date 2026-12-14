#!/usr/bin/env python3
"""Make abacus_cosm400/CLASS_power (and CLASS_transfer) from a CLASS v3.2 run of abacus_cosm400/CLASS.ini.

    cd Cosmologies/abacus_cosm400
    ~/class_public_v3.2/class CLASS.ini ../MuchoUchuu_cosm/muchouchuu_mono_v3.pre      # -> abacus_cosm400.00_z*_{pk,tk}.dat
    python ../MuchoUchuu_cosm/make_c400_class_power.py                                 # -> CLASS_power, CLASS_transfer

Why a post-processing step: monofonIC's CLASS plugin (ClassEngine::getTk) takes the density it calls "matter" from CLASS's
delta_tot, the TOTAL density contrast, which includes photons and massless neutrinos; CLASS's P(k) (z*_pk.dat) uses delta_m
(cdm + baryons + ncdm). Radiation is ~9e-4 of the matter density at z = 2.5 and barely perturbed on these scales, so
delta_tot ~ (1 - 9e-4) delta_m and monofonIC's P(k) is 0.18% below CLASS's at the same A_s. To reproduce MuchoUchuu's ICs,
CLASS_power = P_m(k, z = 2.5) x (delta_tot / delta_m)^2, with delta_m the density-weighted mean of T_cdm, T_b, T_ncdm (the
0.06 eV ncdm is nonrelativistic at z = 2.5, so its weight is omega_ncdm). Checked 2026-12-02: with A_s = 2.109737e-9 (CLASS v3.2's
own sigma8 = 0.8102 solve) this reproduces monofonIC's input_powerspec.txt (x (2 pi)^3, scaled by its D+ ratio) to ~4e-6 at all k.
"""
import re
from pathlib import Path

import numpy as np

here = Path.cwd()
ini = here / "CLASS.ini"
assert ini.is_file(), "run from Cosmologies/abacus_cosm400 (needs CLASS.ini)"
p = {}
for line in ini.read_text().splitlines():
    s = line.split("#", 1)[0].strip()
    if "=" in s:
        k, v = [x.strip() for x in s.split("=", 1)]
        p[k] = v
root = p["root"]
ob, oc, onu = float(p["omega_b"]), float(p["omega_cdm"]), float(p["omega_ncdm"])

pk_file, tk_file = here / f"{root}00_z3_pk.dat", here / f"{root}00_z3_tk.dat"
pk_head = [l for l in pk_file.read_text().splitlines() if l.startswith("#")]
assert any("redshift z=2.5" in l for l in pk_head), f"{pk_file} is not the z = 2.5 output"
pk, tk = np.loadtxt(pk_file), np.loadtxt(tk_file)
assert np.allclose(pk[:, 0], tk[:, 0], rtol=1e-10)
cols = re.findall(r"\d+:(\S+)", [l for l in tk_file.read_text().splitlines() if "1:k" in l][0])
T = {c: tk[:, i] for i, c in enumerate(cols)}
Tm = (oc * T["-T_cdm/k2"] + ob * T["-T_b/k2"] + onu * T["-T_ncdm/k2"]) / (oc + ob + onu)
R = (T["-T_tot/k2"] / Tm) ** 2
P = pk[:, 1] * R

hdr = (f"Matter power spectrum P(k) at redshift z=2.5, monofonIC convention: CLASS P_m x (delta_tot/delta_m)^2\n"
       f"from {pk_file.name} and {tk_file.name} by make_c400_class_power.py; (delta_tot/delta_m)^2 = {R.min():.6f}..{R.max():.6f}\n"
       f"for k={pk[0,0]:g} to {pk[-1,0]:g} h/Mpc, number of wavenumbers equal to {len(P)}\n"
       f"   1:k (h/Mpc)              2:P (Mpc/h)^3")
np.savetxt(here / "CLASS_power", np.c_[pk[:, 0], P], fmt="%24.12e", header=hdr)
(here / "CLASS_transfer").write_text(tk_file.read_text())
print(f"wrote CLASS_power ({len(P)} k, (delta_tot/delta_m)^2 at k = 0.1 h/Mpc: {np.interp(0.1, pk[:, 0], R):.6f}) and CLASS_transfer")
