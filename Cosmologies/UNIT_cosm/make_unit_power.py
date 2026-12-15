#!/usr/bin/env python3
"""Make UNIT_power_z0 (the spectrum Abacus reads for the UNIT-PNG-matched box): their input table renormalised as fastPM did.

    cd Cosmologies/UNIT_cosm && python make_unit_power.py

fastPM renormalises Planck2015Table4LastColumn_matterpower.dat (z = 0) to sigma_8 = 0.8147 (Adrian Gutierrez Adame, 2026-12-14). The factor is
taken from fastPM itself: its nc = 256 LinearDensityK (seed 1, f_NL = 0; /flare/Abacus/helenshao/external/UNIT-PNG_256) equals
WhiteNoiseK x sqrt(C x P_table(k) / V) with C = 0.99638063 at every k (flat to 1e-5; z = 0, no growth factor). Our own top-hat integral of
the table gives sigma_8 = 0.81618, i.e. (0.8147 / 0.81618)^2 = 0.996358, 2e-5 from fastPM's (integration details); we use fastPM's C.
"""
import numpy as np

C = 0.9963806346603475
k, P = np.loadtxt("Planck2015Table4LastColumn_matterpower.dat", unpack=True)
hdr = ("UNIT-PNG linear matter power spectrum at z = 0 for Abacus (ZD_Pk_file_redshift = 0), by make_unit_power.py:\n"
       f"Planck2015Table4LastColumn_matterpower.dat x {C:.10f} (fastPM's renormalisation to sigma_8 = 0.8147, measured from its LinearDensityK)\n"
       "   1:k (h/Mpc)              2:P (Mpc/h)^3")
np.savetxt("UNIT_power_z0", np.c_[k, C * P], fmt="%24.12e", header=hdr)
print(f"wrote UNIT_power_z0: {len(k)} rows, P x {C}")
