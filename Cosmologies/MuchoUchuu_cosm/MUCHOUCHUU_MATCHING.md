# MuchoUchuu-matched linear input (abacus_cosm400)

How the linear power spectrum for the AbacusAurora MuchoUchuu boxes was made, with which CLASS, settings and conventions, and how it was
checked. Last updated 2026-12-02 (AbacusAurora commit 24ab8a4 and later).

## 1. What MuchoUchuu did

MuchoUchuu (1 Gpc/h) made its ICs with monofonIC; its configuration is `Simulations/MuchoUchuu/ic.conf`:

| ic.conf | value |
| --- | --- |
| generator | NGENIC, seed 63067, GridRes 4096 |
| box | BoxLength 1000 Mpc/h |
| ICs | zstart = 24, LPTorder = 3 |
| cosmology | ParameterSet = none; Omega_m = 0.3111, Omega_b = 0.048975, H0 = 67.66, n_s = 0.9665, sigma_8 = 0.8102 |
| transfer | `transfer = CLASS`, `ztarget = 2.5` (CLASS P(k) at z = 2.5, scaled back to zstart with the linear growth factor) |
| background | `ZeroRadiation = true` (no radiation in the growth factor used for that scaling) |

Everything ic.conf does not set takes monofonIC's defaults: **one massive neutrino of 0.06 eV (deg 1), N_ur = 2.046**, YHe = 0.245401,
T_cmb = 2.7255, k_p = 0.05. It was decided that the 0.06 eV neutrino was intended, and that the snapshot list
`Simulations/MuchoUchuu/redshift.txt` (50 snapshots, z = 13.925 to 0) is MuchoUchuu's redshift list.

monofonIC counts the neutrino **inside** Omega_m (unlike SWIFT/FLAMINGO): Omega_c = Omega_m - Omega_b - Omega_nu with
Omega_nu = m_nu / (93.13861 h^2) = 0.001407205459, so **Omega_c = 0.260717794541**.

## 2. CLASS version and settings

| | |
| --- | --- |
| CLASS | **v3.2.0**, the CLASS that monofonIC builds: `wullm/class_public`, branch `monofonic_compatible_dcdm`, commit `6b53c19` ("Change deprecated cpdef to cdef in classy"); pinned by monofonIC's `external/class.cmake` |
| source used | `~/monofonic/build_class/_deps/class-src` (fetched by our monofonIC build), copied to `~/class_public_v3.2` |
| build | `make class CC=mpicc OPTFLAG="-fp-model=precise -O3 -march=native" OMPFLAG="-fiopenmp"` (Intel icx via mpicc, frameworks module): the flags monofonIC's CMake used for its CLASS library; HyRec 2020 |
| binary | `~/class_public_v3.2/class` (not `~/class_public/class`, the v2.9.0 binary of every other Aurora cosmology) |
| settings | `Cosmologies/MuchoUchuu_cosm/muchouchuu_mono_v3.pre` |

`muchouchuu_mono_v3.pre` is monofonIC's own CLASS control file (`input_class_parameters.ini`, written by monofonIC's CLASS plugin
`src/plugins/transfer_CLASS.cc` for this ic.conf; copy in `monofonic_check/`) with the cosmology removed (it is in `CLASS.ini`) and Abacus
outputs added. Verbatim from the plugin: gauge synchronous, extra metric transfer functions, Omega_k = Omega_scf = Omega_fld = 0,
T_cmb 2.7255, YHe 0.245401, `reio_none`, k_per_decade_for_pk = k_per_decade_for_bao = 100, compute_damping_scale, tol_perturbations_integration
1e-8, tol_background_integration 1e-9, hyper_flat_approximation_nu 7000, transfer_neglect_delta_k_S_* (0.17, 0.05, 0.17, 0.13), delta_l_max 1000,
z_max_pk 238.8. **No recombination line**, so v3.2's default (HyRec 2020) applies, as in monofonIC. Changed for Abacus: `output = mPk,dTk`
(plugin: dTk,vTk), `P_k_max_h/Mpc = 50` (plugin: max(20, the grid's kmax), 44.6 h/Mpc for GridRes 4096), `z_pk = 0, 1, 2.5, 3, 7, 24, 49`
(plugin: 24, 2.5, 0), file-output keys.

Cosmology (`Cosmologies/abacus_cosm400/CLASS.ini`): omega_b = 0.022420145751, omega_cdm = 0.119353363012 (= Omega h^2 of the values
above), h = 0.6766, n_s = 0.9665, alpha_s = 0, N_ur = 2.046, N_ncdm = 1, omega_ncdm = 0.000644201361 (= 0.06 eV, CLASS reports m = 0.06 eV),
deg_ncdm = 1, **A_s = 2.109737124431e-09**.

## 3. A_s

monofonIC passes `sigma8 = 0.8102` to CLASS, and CLASS solves for A_s with **sigma8 of total matter at z = 0**. Run with monofonIC's exact
inputs (Omega_b, Omega_cdm, m_ncdm = 0.06, sigma8), CLASS v3.2 finds `A_s = 2.10973712443063639487e-09` (sigma8_m = 0.8102,
sigma8_cb = 0.813689). CLASS.ini gives this A_s directly, as every Aurora cosmology does; that run reproduces the sigma8-input run to 5e-8.

## 4. monofonIC's "matter" is CLASS's delta_tot

monofonIC's CLASS interface (`ClassEngine::getTk` in `class_public/cpp/ClassEngine.cc`) takes the density contrast it uses as "matter" from
CLASS's source `delta_tot`: the **total** density contrast, which includes photons and massless neutrinos. CLASS's P(k) output (`z*_pk.dat`)
uses delta_m (cdm + baryons + ncdm only). At z = 2.5 radiation is ~9e-4 of the density and is barely perturbed on these scales, so
delta_tot ~ (1 - 9e-4) delta_m and **monofonIC's P(k) is 0.18% below CLASS's matter P(k)** at the same A_s (0.998217 at all k > 0.01 h/Mpc).
This is also why monofonIC prints "Measured sigma_8 for given PS normalisation is 0.809945" instead of 0.8102 (radiation is ~3e-4 at z = 0).

Why delta_tot is *smaller* than delta_m although it includes more species: adding radiation adds density but not fluctuations, so the
contrast goes down. The contrast is a density-weighted mean over species:

    delta_tot = delta rho_tot / rho_tot = (rho_m delta_m + rho_r delta_r) / (rho_m + rho_r)

- Inside the horizon, after recombination, photons and massless neutrinos free-stream, so their perturbations have decayed: delta_r ~ 0.
  The numerator is then just rho_m delta_m, but the denominator also contains rho_r, so delta_tot ~ delta_m / (1 + rho_r/rho_m) < delta_m.
  At z = 2.5, rho_r/rho_m ~ 9e-4, so the power, which goes as delta^2, is lower by about 0.18%. These are all the scales in the box.
- Outside the horizon it is the reverse. Adiabatic radiation perturbations there are delta_r = (4/3) delta_m, larger than the matter's,
  so delta_tot is slightly larger than delta_m: (delta_tot/delta_m)^2 = 1.0006 at k ~ 1e-5 h/Mpc, far below the box's lowest k (~6e-3 h/Mpc).

So delta_tot > delta_m only above the horizon. In the box, delta_tot < delta_m.

This is a convention of monofonIC, not a difference in physics between the codes: neither MuchoUchuu's N-body code nor Abacus evolves
radiation (MuchoUchuu: `ZeroRadiation`; Abacus: H^2 = Omega_m a^-3 + Omega_K a^-2 + Omega_X(a), `src/include/Cosmology.cpp`), and both
treat the input spectrum as that of the clustering matter. MuchoUchuu's ICs therefore carry 0.18% less power than CLASS's P_m for
sigma8 = 0.8102, and we reproduce that to match them.

## 5. CLASS_power (what Abacus reads)

Matching MuchoUchuu's ICs needs two parts:
- **A_s = 2.109737e-9**, from CLASS v3.2 (section 3);
- **CLASS_power = P_m(k) x (delta_tot / delta_m)^2 at z = 2.5** (section 4), with delta_m = (omega_cdm T_cdm + omega_b T_b +
  omega_ncdm T_ncdm) / (omega_cdm + omega_b + omega_ncdm) from the z = 2.5 transfer functions (the 0.06 eV neutrino is nonrelativistic
  there) and delta_tot = CLASS's T_tot.

Recipe (from `Cosmologies/abacus_cosm400/`; CLASS writes many files, so run it in a scratch copy and keep only the two outputs):

    ~/class_public_v3.2/class CLASS.ini ../MuchoUchuu_cosm/muchouchuu_mono_v3.pre     # -> abacus_cosm400.00_z*_{pk,tk}.dat
    python ../MuchoUchuu_cosm/make_c400_class_power.py                                # -> CLASS_power, CLASS_transfer
    python ../make_cosm_def.py .                                                      # -> cosm.def

- `CLASS_power`: P_m x (delta_tot/delta_m)^2 at z = 2.5 (670 k from 1.04e-5 to 51.1 h/Mpc), from `abacus_cosm400.00_z3_pk.dat` and `_z3_tk.dat`.
- `CLASS_transfer`: `abacus_cosm400.00_z3_tk.dat` (z = 2.5).
- `cosm.def`: from `make_cosm_def.py`: H0 = 67.66, **Omega_M = 0.3111, Omega_Smooth = 0** (the neutrino clusters with the CDM, as in
  MuchoUchuu's dark-matter-only particles), **ZD_Pk_file_redshift = 2.5**, CLASS_settings = "MuchoUchuu". Abacus scales CLASS_power from
  z = 2.5 to InitialRedshift with its own (radiation-free) growth factor, as monofonIC scales from ztarget to zstart; ZD_f_cluster = 1.

The two scripts do different jobs and both are needed: `make_c400_class_power.py` makes the spectrum file (only c400 needs the delta_tot
step); `make_cosm_def.py` (shared by all cosmologies) makes the Abacus parameter file from CLASS.ini.

### Outputs (`Simulations/MuchoUchuu/MuchoUchuu.par2`, 2026-12-04)

- **DM time slices:** base.def's usual 11 (z = 0.1, 0.3, 0.5, 0.8, 1.1, 1.4, 2.0, 2.35, 3.0, 3.5, 4.0; subP8/subP64 as in base.def), restated
  in MuchoUchuu.par2 because LargeTemplate.par2 (N1500) replaces them.
- **MapLog:** exactly MuchoUchuu's 50 snapshot redshifts (`Simulations/MuchoUchuu/redshift.txt`, z = 13.925 ... 0), replacing
  AbacusAurora's 51 nodes (decision 2026-12-07): 61 epochs per MAP log (50 nodes + the 11 time slices; FLAMINGO 2500^3: ~117).
  The 1500^3 runs used unions: v1 the plain 100-node AbacusAurora + MuchoUchuu union, v2 the pruned 84 (`prune_maplog.py`, below).

Considered and not adopted (2026-12-04; adopted for Uchuu instead, see `../Uchuu_cosm/UCHUU_MATCHING.md`): time slices at all 50 MuchoUchuu
snapshots, ~0.22 TB for 1500^3 and ~2.7 TB for 3456^3:

| Output | Redshifts | Sampler |
| --- | --- | --- |
| all | 0, 0.490, 1.124: their snapshots nearest z = 0, 0.5, 1.1 | every particle |
| subP8 | the other 30 snapshots with z <= 3 (0.022 ... 2.949) | 1/8 |
| subP64 | the 17 snapshots above z = 3 (3.127 ... 13.925) | 1/64 |

## 6. Validation

| check | result |
| --- | --- |
| CLASS_power vs monofonIC's own `input_powerspec.txt` (our monofonIC, this ic.conf; `monofonic_check/`), x (2 pi)^3 (monofonIC writes P/(2 pi)^3), scaled with monofonIC's D+(24)/D+(2.5) = 0.0509181/0.360375, cubic-spline interpolation in log-log | **mean +1.6e-6, max 1.8e-5** over 6e-3 < k < 20 h/Mpc |
| the same with log-log *linear* interpolation | +-8e-4 at the BAO wiggles: an interpolation artefact, not a difference |
| A_s-input run vs CLASS's sigma8-input run | 5e-8 |
| all 197 cosm.def files regenerated after the make_cosm_def.py changes | byte-identical |
| Abacus 256^3 smoke run (job 9143829, the first c400 version), z = 99 -> 49, vs noise x sqrt(P) | phases r ~ 0.999; correlated power / linear = 1.000 +- 0.001 at k < 0.2 h/Mpc |
| **1500^3 IC check** (job 9153534, the production N1500 par2 at 24ab8a4 run z = 99 -> 24, all particles; 1/4 of them on a 256^3 CIC grid) vs (A) noise x sqrt(CLASS_power x [D(24)/D(2.5)]^2) | r = 1.00000 at k < 0.025, 0.99977 at 0.05-0.1, 0.9985 at 0.1-0.2 h/Mpc; correlated power / linear = 0.9995 at k < 0.1, 0.9986 at 0.1-0.2 h/Mpc (falling at higher k from the grid assignment, as in the 256^3 test) |
| the same particles vs (B) monofonIC's own density field for this ic.conf at z = 24 (GridRes 256, testing-mode `delta`) | r = -1.00000 at k < 0.025 (monofonIC's testing `delta` = laplacian of phi has the opposite sign to the density, as in the FLAMINGO N256 validation), \|r\| = 0.9985 at 0.1-0.2 h/Mpc; correlated power ratio 0.9995 at k < 0.1 h/Mpc |

**Orientation:** Abacus particle axes (x, y, z) = monofonIC's grid axes (z, y, x), i.e. x and z are swapped relative to monofonIC (and to
the noise slabs, whose k_z is our x), exactly as found for the FLAMINGO Panphasia ICs. This is a property of the external-noise reader,
not a phase error; it is a mirror transformation, so statistics are unchanged, but object-by-object comparisons with MuchoUchuu (halo
positions, density fields) must swap our x and z (or theirs) first. Scripts and output: `AbacusAurora-run-mu1500/untracked/check_iccheck_z24.{py,txt}`.

**Fix (2026-12-03): read the slabs as `ZD_WhiteNoiseLayout = "xfast"`.** The reader's two layouts differ only by a transpose within each
k_y slab (zfast reads element `x*N0 + z`, xfast `z*N0 + x`), so reading monofonIC's z-fastest slabs as "xfast" swaps k_x and k_z, and the box
comes out in monofonIC's orientation. No code change; `Simulations/MuchoUchuu/MuchoUchuu.par2` now sets "xfast". Re-check (job 9153844, same
par2 with "xfast"): **Abacus (x, y, z) = monofonIC (x, y, z)**, r = 1.00000 at k < 0.025 h/Mpc, correlated power 1.0000 / 0.9996 / 0.9999 /
0.9996 in the four shells below k = 0.1 h/Mpc (`check_iccheck_z24_xfast.txt`). The FLAMINGO boxes keep "zfast" (their convention).
The production 1500^3 box (job 9153945) was launched from 24ab8a4 with `-P 'ZD_WhiteNoiseLayout="xfast"'` (recorded in its jobspec.sh),
before the par2 change was committed.

**Production 1500^3 run (job 9153945, 2026-12-03):** `/flare/Abacus/helenshao/AbacusAurora_MuchoUchuu_N1500`; z = 99 -> 0 in 378 steps,
30 min on 4 debug-scaling nodes (2 node-hours), exit 0; abacus.par has ZD_WhiteNoiseLayout = "xfast", 100 MapLog nodes. check_box_outputs.sh:
PASS (11 time slices x 8 files, MapLogs at z = 0, all 96 checksums match); 30 GB subsamples, 7 GB MapLogs; no MapLog-length overflow.
With the plain 100-node MapLog union it recorded 79 MapLog epochs and 11 time slices; 10 nodes were lost (two in one step), among them
the MuchoUchuu snapshots 7.026 and 2.165.

**Production 1500^3 run v2 (job 9160691, 2026-12-04; the current setup):** `/flare/Abacus/helenshao/AbacusAurora_MuchoUchuu_N1500_v2`,
launched from `~/InitialConditions/AbacusAurora-run-mu1500v2` at 06dda43 (the committed production par2, "xfast" in the par2 itself, pruned
84-node MapLog, usual 11 slices; only SimName set by `untracked/AbacusAurora_MuchoUchuu_N1500_v2.par2`), code 25e7b5d9. z = 99 -> 0 in
378 steps, 29 min on 4 debug-scaling nodes, exit 0. check_box_outputs.sh: PASS (11 slices x 8 files, all 96 checksums match); 30 GB
subsamples, 6.9 GB MapLogs. MapLog epochs (from LastMapLogRedshift in every step state): 75 nodes recorded, 8 at a time slice, and z = 0
by the final-redshift MapLog (step 377, DoMapLogTimeSlice = 1): **all 84 nodes, and so all 50 MuchoUchuu snapshots, have their own epoch**;
87 epochs per MAP log in total.

**Pre-3456^3 tests (2026-12-06):**
1. **3456^3 IC check** (job 9176284): the committed production N3456 par2 (main c5d6217: Base class, 8 x 4 on 16 debug-scaling nodes,
   "xfast", c400) run z = 99 -> 24 with all particles, as `/flare/Abacus/helenshao/AbacusAurora_MuchoUchuu_N3456_ICcheck_z24` (223 GB,
   deletable); 50 steps in 11.9 min (~3 node-hours), exit 0; peak ~165 GiB per rank (~330 GiB per node). Launched from
   `~/InitialConditions/AbacusAurora-run-mu3456`; analysis `untracked/check_iccheck_z24_N512.{py,txt}` (1/16 of the particles, 512^3 CIC grid,
   modes up to |k| = 256 per axis, k < 2.8 h/Mpc with the cube corners). Orientation: Abacus (x, y, z) = noise (x, y, z) = monofonIC (x, y, z).
   vs (A) noise x sqrt(CLASS_power x [D(24)/D(2.5)]^2): r = 1.00000 at k < 0.025, 0.99980 at 0.05-0.1, 0.99887 at 0.1-0.2 h/Mpc; correlated
   power / linear = 1.0001, 0.9993, 0.9999, 0.9996 in the four shells below k = 0.1 h/Mpc. Above k ~ 0.4 h/Mpc r and the correlated power fall
   with k/k_Nyquist of the 512^3 analysis grid (grid assignment, aliasing, the 1/16 subsample), as in the 1500^3 check at the same k/k_Nyquist.
2. **High-k mode set vs monofonIC** (GridRes 512, zstart 24, their ic.conf): the same particles vs (B) monofonIC's own field give r and
   correlated power equal to (A) shell by shell to <= 1e-4 at every k up to 2.8 h/Mpc, corners included. r = -1 there because monofonIC's testing `delta`
   (= wn x get_amplitude, written also as the generic output's DM_delta) has the opposite sign to the density of its own particles:
   -div of its displacement field (generic output DM_dx/dy/dz, the displacements added to the lattice) correlates with it at r = -0.99998
   (same GridRes 512 run, 2026-12-07). So our particles and monofonIC's have the same sign; nothing to flip. I.e. the noise x sqrt(P) that Zeldovich-MPI builds and monofonIC's field agree mode by mode over the whole 512^3 cube.
3. **MapLog at Base-class time steps:** with the step history of FLAMINGO D3A 2500^3 (Base class, 1059 steps), every MuchoUchuu snapshot is
   at least 1.30 steps (z = 13.925; the rest >= 1.8) from any other MapLog node or time slice, so none can share a step. Base steps are 3-4x
   smaller than Large (dln a ~ 0.0034 / 0.0022 / 0.0044 / 0.0114 at z = 0.1 / 1 / 3 / 10, vs 0.0136 / 0.0073 / 0.0109 / 0.0296).

Running monofonIC for this check needed three edits to ic.conf, because our build is Willem Elbers's fork (`wullm/monofonic`,
`output_k_space_slabs` 2de3faa): Omega_c instead of Omega_m (the fork ignores Omega_m), Omega_L removed (the fork rejects it), and every
default written out (the fork looks up its default set as "Planck2018EE+BAO+SN" but names it "Planck2018EE", so unset parameters are
garbage). The edited config is `monofonic_check/mono.conf`; GridRes 128 (the P(k) does not depend on it).

**Halo check against MuchoUchuu's own run (2026-12-07):** MuchoUchuu's seed-53099 realisation (Tomo Ishiyama's MPI-Rockstar catalogs,
§7) vs our 1500^3 box with the same noise: `AbacusAurora_MuchoUchuu_seed53099_N1500` (job 9179198, committed par2 c551d0d + seed-53099
`ZD_WhiteNoise` = monofonIC NGENIC seed 53099, GridRes 4096, job 9179191; 380 steps, 28 min on 4 nodes, exit 0). Launched from
`~/InitialConditions/AbacusAurora-run-mu53099`; analysis `untracked/compare_rockstar.py` -> `untracked/compare_rockstar_z<z>.txt`.
At z = 0 (their snapshot 050; 4.2e6 hosts > 1e12, 4.5e5 > 1e13 Msun/h; our subP8, every 2nd particle):
- Orientation: of the 48 axis permutations x reflections of their positions, the identity gives r(k < 0.1) = +0.951, the next best
  +0.050, so Abacus (x, y, z) = MuchoUchuu (x, y, z), with Rockstar [0, L) = Abacus [-L/2, L/2) + L/2.
- Their hosts > 1e13 vs our matter: r = 0.968, 0.978, 0.969, 0.945 in the shells 0.006-0.1 h/Mpc, 0.883 at 0.1-0.2, 0.775 at 0.2-0.4,
  0.662 at 0.4-0.8 (halo stochasticity); bias 1.38-1.42, scale independent.
- Halo by halo: for their 2000 most massive hosts (4e14-3.1e15 Msun/h), our highest 1.5 Mpc/h-smoothed density peak within 6 Mpc/h is a
  median 0.99 Mpc/h away (90%: 1.38; the 1024^3 analysis grid has 0.98 Mpc/h cells), vs 5.58 Mpc/h for random points; the peak
  overdensity ranks with their Mvir at Spearman +0.91. So their monofonIC NGENIC noise = ours (no modified random numbers), and the
  same sign, orientation and amplitude: the MuchoUchuu phases are reproduced.

At z = 1.032 (their snapshot 033, a = 0.492094; 3.4e6 hosts > 1e12, 2.1e5 > 1e13): orientation identity r(k < 0.1) = +0.938 (next best
+0.054); hosts > 1e13 vs our matter r = 0.954, 0.977, 0.964, 0.931 at 0.006-0.1 h/Mpc, 0.860, 0.760, 0.677 above; bias 2.5-2.8 at
k < 0.1, rising to 3.4 at 0.2-0.4 and 4.4 at 0.4-0.8 h/Mpc (these halos are rarer peaks at z = 1, so their bias is more scale dependent;
at z = 0 it is flat); their 2000 most massive hosts (1.1e14-6.6e14) are a median 1.00 Mpc/h from our peak (90%: 1.44) vs 5.58 for random
points, Spearman +0.84. Same conclusion at both redshifts.

Plots (`AbacusAurora-run-mu53099/untracked/plots/`, scripts `plot_vs_rockstar.py`, `peaks_vs_rockstar.py`):
- Density peaks of our subP8 matter (Gaussian R = 1 Mpc/h, 0.98 Mpc/h cells; no halo finder), their N most massive hosts vs our N highest
  peaks: cross r(k < 0.1) = 0.97-0.98 (z = 0) and 0.93-0.97 (z = 1.032) for N = 1e4-2e5; P ours/theirs 0.90-1.12 at k < 0.1 (peak height
  is not mass); 96-97% of their top 1e3 / 1e4 hosts have one of our top 2e3 / 2e4 peaks within 1.5 Mpc/h (random points: 0%).
- FoF (b = 0.2 on subP8, mass x 8): their top 2000 hosts are a median 0.23 (z = 0) / 0.18 (z = 1.032) Mpc/h from our nearest FoF halo
  (93% / 97% within 1 Mpc/h); M_FoF / M200b = +0.023 / +0.050 dex, scatter 0.042 / 0.056 dex. Halo P(k) of the same number of most massive
  halos: ours/theirs 0.95 (z = 0) / 1.02 (z = 1.032) at k < 0.1; raw (incl. shot noise) 0.94 / 0.97 at k = 0.3-1.3, cross r = 0.90 / 0.88 at
  k = 1 (`replot_halo_pk.py`). Above k ~ 0.25 the halo clustering is below 1/n, so the shot-subtracted ratio is not meaningful there (it
  dropped to 0.4 at k = 1 in the first version of the plot); the offset is a selection effect (FoF vs Rockstar masses), not the ICs. Mass function: our FoF 10-15% above their M200b at 1e13-1e14 (FoF vs SO).

At z = 1.032 (their snapshot 033; 3.4e6 hosts > 1e12, 2.1e5 > 1e13 Msun/h; `untracked/compare_rockstar_z1.032_provisional.txt`; its host
list, `hosts_033_M1e12.partial`, was written by another process, and our own independent extraction is byte-identical, 3411171 hosts):
- Orientation: identity r(k < 0.1) = +0.938, next best +0.054.
- Their hosts > 1e13 vs our matter: r = 0.954, 0.977, 0.964, 0.931 at 0.006-0.1 h/Mpc, 0.860 at 0.1-0.2, 0.760 at 0.2-0.4, 0.677 at
  0.4-0.8; bias 2.5-2.8 at k < 0.1, rising to 3.0-4.4 above (scale-dependent bias of rarer halos at z = 1).
- Halo by halo: their 2000 most massive hosts (1.1e14-6.6e14 Msun/h): median offset 1.00 Mpc/h (90%: 1.44) vs 5.58 for random points;
  Spearman +0.84. Same conclusion as at z = 0.

## 7. Still to confirm with the MuchoUchuu team

Our reconstruction assumes their monofonIC behaves like ours. Asked of Paco (2026-12-02): their monofonIC log (its first lines give the git
revision, hence the pinned CLASS and whether it predates monofonIC's 2020-08 NGENIC phase sign flip), `input_class_parameters.ini`,
`input_powerspec.txt`, and a subsampled DM snapshot or a halo catalog to compare phases, orientation and amplitude.

**Received 2026-12-07** (Tomo Ishiyama, for their seed = 53099 run; `seed53099/`): `53099_monofonic.log`, `input_class_parameters.ini`,
`input_powerspec.txt`, `Simulations/MuchoUchuu/ic-53099.conf` (2026-12-08; identical to `ic.conf` except `seed=53099`), and MPI-Rockstar halo/subhalo catalogs at z = 0 and 1.032 (snapshots 050, 033;
`/flare/Abacus/helenshao/external/MuchoUchuu_seed53099_rockstar/`, 10.5 + 11.6 GB bz2).
- Their run: monofonIC built 2024-10-14 (Fujitsu clang, Fugaku-like; git revision not recorded), NGENIC, 4096 MPI tasks, 4096^3 particles
  on an sc lattice, 3LPT, PLT correction off, Gadget-HDF5 output; same sigma_8 (0.8102, measured 0.809945), D+_start/D+_target =
  0.0509181/0.360375 (so zstart 24, ztarget 2.5) as our monofonIC run.
- **Their `input_powerspec.txt` = ours** (`monofonic_check`-style GridRes 512 run with CLASS v3.2): P_dtot(a = 0.04) agrees to <= 2.6e-5 at
  every k from 1e-4 to 20 h/Mpc (mean ratio 1.000000 +- 3e-6 per decade), so `CLASS_power`, which matches our monofonIC to 2e-5, is their
  spectrum. Their CLASS parameter names are the v2-era ones (`compute damping scale`, `tol_perturb_integration`), P_k_max 44.6 h/Mpc,
  z_max_pk 199, YHe 0.245421 (ours 0.245401; their ic.conf has a redeclaration at line 86); none of these matter at that level.

## 8. History

- 2026-11-30, first version: CLASS v2.9.0 (`~/class_public`) with `muchouchuu_mono.pre`, a copy of `FLAMINGO_cosm/flamingo_prod.pre`
  (FLAMINGO's monofonIC plugin settings, the same precision block) with YHe = 0.245401 and z_pk adding 2.5, RECFAST (v2.9's default);
  A_s = 2.109992e-9 from a trial run rescaled to my own sigma8 integral (CLASS v2.9.0's sigma8 input segfaults: uninitialised
  alpha_idm_dr/beta_idr pointers freed in the shooting; fixed copy in `~/class_public-sigma8fix`). Its P(k) was 0.18% above monofonIC's.
- 2026-12-02, option 4: CLASS v3.2 as monofonIC; the 0.18% traced to monofonIC's delta_tot, not to A_s; `muchouchuu_mono.pre` removed.

## 9. Files and repositories

| what | where |
| --- | --- |
| MuchoUchuu inputs | `Simulations/MuchoUchuu/ic.conf`, `redshift.txt`, `doc.md` |
| cosmology | `Cosmologies/abacus_cosm400/` (`CLASS.ini`, `CLASS_power`, `CLASS_transfer`, `cosm.def`) |
| CLASS settings, spectrum script, this file | `Cosmologies/MuchoUchuu_cosm/` (`muchouchuu_mono_v3.pre`, `make_c400_class_power.py`, `MUCHOUCHUU_MATCHING.md`) |
| monofonIC reference outputs | `Cosmologies/MuchoUchuu_cosm/monofonic_check/` (`mono.conf`, `mono.log`, `input_class_parameters.ini`, `input_powerspec.txt`, `input_transfer.txt`) |
| cosm.def generator | `Cosmologies/make_cosm_def.py` (c400-motivated additions: section 10) |
| tables | `Cosmologies/cosmologies.csv`, `neutrino_cosms.csv`, `README.md` (c400 row and section) |
| CLASS v3.2 | `~/class_public_v3.2` (copy of `wullm/class_public` `monofonic_compatible_dcdm` @ 6b53c19) |
| monofonIC (CLASS) | `~/monofonic/build_class/monofonIC` (`wullm/monofonic` `output_k_space_slabs` 2de3faa + local header edits) |
| monofonIC (noise) | `~/monofonic-ngenic` (branch `ngenic-k-space-slabs`: generic k-space slab writer, `[random] k_space_slab_dir`) |
| white noise | `/flare/Abacus/helenshao/ICs/muchouchuu_ngenic_N4096/noise` (NGENIC seed 63067, N0 4096, 2049 slabs, `noise_sha256.txt`) |
| noise job and tests | `abacus/subprojects/zeldovich_mpi/neutrino_validation/muchouchuu_ngenic_noise/` |
| sims | `Simulations/MuchoUchuu/` (`MuchoUchuu_N1500.def` Large class, `MuchoUchuu_N3456.def` Base class, `MuchoUchuu.par2`, `boxes/`) |

## 10. make_cosm_def.py changes made for c400

Both are generic and opt-in; every other cosm.def regenerates byte-identical.
- `# cosm.def: <key> = <value>` lines in a CLASS.ini override two derived keys (only these): `Omega_Smooth` and `ZD_Pk_file_redshift`.
  c400 uses `Omega_Smooth = 0` (neutrinos cluster) and `ZD_Pk_file_redshift = 2.5` (CLASS_power at monofonIC's ztarget).
- The `# Run:` line naming `muchouchuu_mono_v3.pre` sets `CLASS_settings = "MuchoUchuu"` (alongside "FLAMINGO" and "AbacusAurora").
