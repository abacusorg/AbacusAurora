# Uchuu-matched box: cosmology, linear input and setup

Provenance of the AbacusAurora run matched to Uchuu (2 Gpc/h). DRAFT 2026-12-03, updated 2026-12-04 with Uchuu's 2LPTic parameter file
(`param_uchuu2000_planck2016`, from the Uchuu team). Items marked **TBD** are not yet known.

## 1. What Uchuu did

Sources: Ishiyama et al. 2021, MNRAS 506, 4210 (arXiv:2007.14720), section 2; https://www.skiesanduniverses.org/Simulations/Uchuu/.

| | Uchuu |
| --- | --- |
| box, particles | 2000 Mpc/h, 12800^3 (particle mass 3.27e8 Msun/h), softening 4.27 kpc/h |
| N-body code | GreeM |
| IC code | **parallel 2LPTic** ("we used the parallel 2LPTic code", http://cosmo.nyu.edu/roman/2LPT/), "modified substantially" by the Uchuu team to generate the large ICs; they are not sure the modified and original codes give the same phases |
| starting redshift, LPT order | z_init = 127, 2LPT |
| transfer function | CAMB (online version); the linear P(k) is published (section 3) |
| random seed | **89048** (`Seed`, param_uchuu2000_planck2016) |
| IC FFT mesh | `Nmesh` = `Nsample` = **12800**; `SphereMode 0` (the full cube of modes, \|k_i\| < k_Nyquist) |
| IC particle load | `GlassFile glass1_le` with `GlassTileFac 12800`: a one-particle glass tiled 12800 times, i.e. a regular grid |
| normalisation | `WhichTransfer 2`: CAMB transfer function `camb_planck2016_tf_z0.dat` (z = 0) with `PrimordialIndex 0.9667`, **renormalised to `Sigma8 0.8159`** by 2LPTic ("program normalizes") |
| 2LPTic cosmology | `Omega 0.3089`, `OmegaLambda 0.6911`, `OmegaBaryon 0.048663` (the website lists 0.0486), `HubbleParam 0.6774`, `Redshift 127` |
| snapshots | 50, z = 13.96 ... 0: `Uchuu_snapshot_redshift_scalefactor.txt` (https://www.skiesanduniverses.org/resources/Uchuu_snapshot_redshift_scalefactor.txt) |
| public IC particles | a 0.5% subsample of the ICs (Data Release 1, `snapdir_000`, Gadget-2 format, ~1e10 particles, 320 GB) |
| IC particle IDs | lattice index (x, y, z) -> ID = Ngrid^2 x + Ngrid y + z, Ngrid = 12800 (Tomo Ishiyama, 2026-12-08); the 0.5% subsample (`U2000_000_samp0p005.gad.{0..199}`, 200 x 1.6 GB) is at https://hpc.imit.chiba-u.jp/~ishiymtm/Uchuu/snapdir_000/, copied to `/flare/Abacus/helenshao/external/Uchuu_snapdir_000/` |
| 2LPTic random numbers | **modified** by the Uchuu team (Tomo Ishiyama, 2026-12-07); code to come |
| phase check (2026-12-08) | **FAIL, as expected**: all 1.05e10 snapdir_000 particles (ID -> lattice, offset 0), displacements averaged on a 128^3 Lagrangian grid (`/flare/Abacus/helenshao/external/uchuu_psi_lagr_M128.npy`) vs psi = i k/k^2 x seed-89048 noise x sqrt(P(z = 127)), 48 axis frames: best r(k < 0.05) = 0.05 (median 0.012); the r = 0.3-0.5 in the lowest shell (26 mode components, ~9 independent k) occurs in 17 of 48 frames and is chance. Control (our z = 24 particles vs their noise): r = 0.977, 0.9995 at k = 0.002-0.013. psi rms 0.051 measured vs 0.052 predicted, so the amplitude (P and growth) matches to ~3%. monofonIC's NGENIC plugin reproduces public 2LPTic's RNG line by line, so the difference is in Uchuu's modified generator (or a different seed). `Uchuu.par2` keeps a placeholder ZD_WhiteNoise. |

## 2. Cosmology

Planck 2015 (A&A 594, A13), Table 4, rightmost column (TT,TE,EE+lowP+lensing+ext; `Planck15_Table4.png`), as listed on the Uchuu page:

| omega_b | omega_c | H0 | n_s | sigma_8 | Omega_m | Omega_Lambda | Omega_m h^2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.02230 | 0.1188 | 67.74 | 0.9667 | 0.8159 | 0.3089 | 0.6911 | 0.14170 |

Planck's base model includes one 0.06 eV neutrino inside Omega_m (0.02230 + 0.1188 + 0.00064 = 0.14174 = Omega_m h^2). Uchuu is dark-matter
only, so all of Omega_m = 0.3089 is in the particles: in Abacus `Omega_M = 0.3089`, `Omega_Smooth = 0` (ZD_f_cluster = 1).

The spectrum Uchuu actually used has no massive-neutrino suppression, despite the listed 0.06 eV (checked 2026-12-11): at equal sigma_8,
`Uchuu_power_z0` matches our massless-neutrino CLASS spectrum in this cosmology (`../tng_planck2015_class`) to <= 0.4% at k = 1e-3 .. 3 h/Mpc,
while the CLASS spectrum with one 0.06 eV neutrino (`../tng_planck2015_nu`) is 2.7% / 2.0% higher at k = 1e-3 / 1e-2 and 0.3% lower at
k >= 0.3 (the ~8 f_nu = 3.6% free-streaming step). So the CAMB run behind `camb_planck2016_tf_z0.dat` most likely had m_nu = 0 (or counted the
neutrino density as CDM); not confirmed with Tomo. Our box reproduces Uchuu's spectrum either way, since it is built from their transfer file.
The UNIT-PNG spectrum (`../UNIT_cosm`, same listed cosmology) does contain the neutrino step: UNIT / Uchuu = 1.04 at k = 1e-3, 1.03 at 1e-2.

## 3. Linear P(k)

No CLASS run (so no CLASS-version question): we rebuild 2LPTic's own spectrum from its inputs.

- `camb_planck2016_tf_z0.dat`: the CAMB transfer function Uchuu's 2LPTic read (`WhichSpectrum 0`, `WhichTransfer 2`, `FileWithInputTransfer`;
  sent by Tomo Ishiyama, 2026-12-07). Columns k [h/Mpc], T; 1048 rows, k = 1.04e-5 .. 5050 h/Mpc.
- `Uchuu_power_z0` (what Abacus reads): `make_uchuu_power.py` = k^0.9667 T^2 (`PrimordialIndex`), normalised to sigma_8 = 0.8159 (`Sigma8`;
  top hat, R = 8 Mpc/h), as 2LPTic does ("program normalizes"). The transfer file is sparse at large scales (Delta ln k up to 0.20 at
  k < 0.05 h/Mpc, 0.08 around the BAO), so how T is interpolated between its rows matters by up to 0.3-0.6% at k < 0.3 h/Mpc (linear vs
  cubic spline in log-log), and Abacus splines whatever table it reads. The script therefore writes a dense table (Delta ln k = 0.005,
  4000 rows) with T interpolated linearly in log-log, as N-GenIC's tabulated-spectrum routine does; **to be confirmed from Uchuu's 2LPTic
  code** (`INTERP = "spline"` is the other choice).
- `linear_pk.txt`: the CAMB P(k) table published on the Uchuu page (`camb_uchuu_matterpower_z0.dat`; 887 rows, k = 1e-4 .. 4962.5 h/Mpc,
  own sigma_8 0.815697). It is the same CAMB spectrum: vs the transfer file spline-interpolated (both normalised to sigma_8 = 0.8159) it
  agrees to <= 0.05% at k > 0.05 h/Mpc and is 0.15% higher at k < 0.01 h/Mpc. Used until 2026-12-07 (rescaled x 1.000499); kept for reference.
- `cosm.def` (hand-written; make_cosm_def.py does not apply): H0 = 67.74, Omega_M = 0.3089, Omega_Smooth = 0, Omega_DE = 0.6911,
  `ZD_Pk_filename = "$PAR2_DIR$/Uchuu_power_z0"`, `ZD_Pk_file_redshift = 0`. Abacus scales the table from z = 0 to InitialRedshift with
  its own growth factor (no radiation, scale independent), as 2LPTic scales its z = 0 spectrum to z = 127.

## 4. Our setup

| | AbacusAurora Uchuu box |
| --- | --- |
| box, particles, CPD | **2000 Mpc/h, 3000^3, CPD 675** ("Considerations for Aurora.md"; confirmed 2026-12-03) |
| resolution class | **Large** (interparticle spacing 0.667 Mpc/h): `LargeTemplate.par2`, softening = spacing/30 = 0.0222 Mpc/h, TimeStepAccel 0.5, Map_AccretionLookahead 1, Large MAP tuning |
| decomposition | 16 capacity nodes x 2 ranks = 8 x 4 (NumZRanks = 4): ~84 slabs per x-rank, ~169 cells per z-column, 1.7e9 particles/node |
| ICs | embedded Zeldovich-MPI with PLT at InitialRedshift = 99 (base.def), from Uchuu's white noise (TBD) and `Uchuu_power_z0` |
| outputs | DM time slices at all 50 Uchuu snapshots: "all" at z = 0, 0.49, 1.12 (the snapshots nearest 0, 0.5, 1.1), "subP8" at the other 30 with z <= 3, "subP64" at the 17 above z = 3 (~1.6 TB; an "all" slice ~230 GB); MapLog = AbacusAurora's 51 nodes minus those within one time step of an Uchuu snapshot and minus the snapshots themselves (34 nodes; `Simulations/MuchoUchuu/prune_maplog.py`): 84 epochs per MAP log; no light cones; FinalRedshift 0 |
| cost | ~15 node-hours (~2e9 particles/node-hour at Large res), ~1 h on 16 capacity nodes |
| code | abacus aurora 25e7b5d9 or later (ZD_WhiteNoise keys) |

## 5. White noise (generated 2026-12-04; phases not yet validated against Uchuu's ICs)

**Generated:** `/flare/Abacus/helenshao/ICs/uchuu_ngenic_seed89048_N4096/noise/output_k_space_slab_y.{0..2048}` (2049 slabs of 4096^2 complex
doubles, 513 GB, read-only; checksums in `../noise_sha256.txt`), by job 9160146 (2 debug nodes, 64 ranks, 16 min): `~/monofonic-ngenic`
(monofonIC 2de3faa + the generic slab writer), `generator = NGENIC`, `seed = 89048`, GridRes 4096, BoxLength 2000. Config and job script:
`abacus/subprojects/zeldovich_mpi/neutrino_validation/uchuu_ngenic_noise/` (`Uchuu_noise_N4096.conf`, `pbs_uchuu_noise_N4096.sh`). Checks: all
2049 files present with the right size; all 8.3e6 modes with |k| < 128 per axis bit-identical to a 256^3 seed-89048 dump
(`/flare/Abacus/helenshao/ICs/uchuu_ngenic_test/ref256/`). `Simulations/Uchuu/Uchuu.par2` still points at a placeholder directory until the
phases are validated against Uchuu's IC subsample.

With seed 89048 (parameter file). The original 2LPTic draws its Fourier modes with N-GenIC's scheme (GSL ranlxd1, a seed table over (k_x, k_y) columns, random phase and Rayleigh
amplitude). monofonIC's `NGENIC` generator is written to reproduce it, so with Uchuu's seed the noise can be dumped by `~/monofonic-ngenic`
(`[random] generator = NGENIC`, `seed = <Uchuu's>`, `k_space_slab_dir`, `k_space_slabs_only = yes`), as for MuchoUchuu. N-GenIC modes are the
same for any mesh size, so Uchuu's exact mesh matters only for the high-k cutoff. To check before running: that monofonIC's NGENIC matches
2LPTic's conventions (sign, axis order, mode set) AND that the Uchuu team's modified 2LPTic kept the original's random numbers (they
are not sure), against the public 0.5% IC subsample. If it did not, the phases need their modified code. Until the noise exists, `Simulations/Uchuu/Uchuu.par2`
points `ZD_WhiteNoise` at a directory that does not exist, so a run stops at setup instead of silently using random phases from ZD_Seed.

## 6. Files

| what | where |
| --- | --- |
| Uchuu inputs | `Cosmologies/Uchuu_cosm/`: `linear_pk.txt`, `camb_planck2016_tf_z0.dat`, `Planck15_Table4.png`, `Uchuu_snapshot_redshift_scalefactor.txt`, `param_uchuu2000_planck2016` (their 2LPTic parameter file) |
| spectrum Abacus reads, script | `Cosmologies/Uchuu_cosm/Uchuu_power_z0`, `make_uchuu_power.py` |
| cosmology for Abacus | `Cosmologies/Uchuu_cosm/cosm.def` |
| sims | `Simulations/Uchuu/` (`Uchuu_N3000.def`, `Uchuu.par2`, `boxes/AbacusAurora_Uchuu_N3000.par2`) |
| noise writer | `~/monofonic-ngenic` (see `Cosmologies/MuchoUchuu_cosm/MUCHOUCHUU_MATCHING.md`) |
