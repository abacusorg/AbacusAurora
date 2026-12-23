# UNIT-PNG-matched box: cosmology, linear input and white noise

Provenance of the AbacusAurora run matched to the UNIT-PNG 1 Gpc/h boxes. Started 2026-12-11, updated 2026-12-14 with fastPM's answers and
its nc = 256 fields. Items marked **TBD** are not yet known.

## 1. What UNIT-PNG did

Sources: Santi Avila and Adrian Gutierrez Adame (Slack, 2026-12-11 and 12-14); arXiv:2506.06200 (aliasing study).

| | UNIT-PNG |
| --- | --- |
| box | 1000 Mpc/h |
| N-body code | L-Gadget2 |
| IC code | fastPM, 2LPT, first snapshot written at z = 99 (used as the L-Gadget2 ICs; not preserved) |
| white noise | N-GenIC's generator, **seed 1**, mesh **4096**, no k-cut of the noise |
| fixing / pairing | fixed amplitudes (\|W\| = 1) and inverted phases (W -> -W); the inversion is applied to the Gaussian field, **before** f_NL |
| PNG | local, **f_NL = +100**, `scalar_amp = 2.1352e-9`, `scalar_pivot = 0.05` (Mpc^-1), `kmax_primordial_over_knyquist = 1.0` (the default 0.25 removed most of the signal; aliasing of the square is negligible for most uses, 2506.06200) |
| cosmology | Omega0 0.3089, OmegaLambda 0.6911, OmegaBaryon 0.048206, HubbleParam 0.6774, sigma8 0.8147, ns 0.9667 (the setup of the Gaussian UNIT sims) |
| linear P(k) | `Planck2015Table4LastColumn_matterpower.dat` at z = 0 (k [h/Mpc], P [(Mpc/h)^3], 728 rows, Delta ln k = 0.02, k = 1e-4 .. 206 h/Mpc), **renormalised by fastPM to sigma8 = 0.8147** |
| particles, snapshots | 4096^3 (m_p = 1.24e9 Msun/h; Gutierrez Adame et al. 2024); 129 snapshots log-spaced in a from z = 99 to 0 (scale factors: ~/InitialConditions/UNIT-PNG-redshifts.txt); baseline-paper snapshot a = 0.5032 (z = 0.98728) |
| check fields | fastPM nc = 256 WhiteNoiseK and LinearDensityK for seed 1, inverted, f_NL = 0 and 100: `/flare/Abacus/helenshao/external/UNIT-PNG_256/` (bigfile blocks: complex64, shape (256, 256, 129) = (k_x, k_y, k_z >= 0); WhiteNoiseK is the same file for both f_NL) |

## 2. Linear P(k)

The table integrates (top hat, R = 8 Mpc/h) to sigma_8 = 0.8162 (Planck 2015's own value is 0.8159); fastPM renormalises it to 0.8147.
fastPM's LinearDensityK = WhiteNoiseK x sqrt(C P_table / V) with **C = 0.99638063** flat to 1e-5 at every k, at z = 0 (no growth factor).
`make_unit_power.py` writes `UNIT_power_z0` = C x the table, which `cosm.def` reads at z = 0.

Shape: the table contains the 0.06 eV neutrino free-streaming step (at equal sigma_8 it matches our CLASS spectrum with one 0.06 eV neutrino,
`../tng_planck2015_nu`, to <= 1% at k = 1e-3 and <= 0.2% at k >= 0.01 h/Mpc; TNG's CAMB table to <= 0.5%). The same listed cosmology as
Uchuu, but Uchuu's spectrum has no neutrino step: UNIT / Uchuu = 1.04 at k = 1e-3, 1.03 at 1e-2 (see `../Uchuu_cosm/UCHUU_MATCHING.md`).

## 3. Our white noise and the f_NL recipe

Raw N-GenIC Gaussian noise from monofonIC's NGENIC plugin (`~/monofonic-ngenic`, k-space slab writer), seed 1, GridRes 4096, BoxLength 1000:
`/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_N4096/noise/output_k_space_slab_y.{0..2048}` (config and PBS script in that directory;
job 9190763, 2026-12-11, 10 min on 2 debug nodes; 2049 slabs, 513 GB, sha256 in `noise_sha256.txt`; spot check: <|w|^2> = 0.9999,
Re/Im variance 0.500/0.500, Nyquist planes zero; the first attempt, job 9190665, hit MPI's 600 s progress timeout during slow /flare writes,
so the script sets MPIR_CVAR_PROGRESS_TIMEOUT=0). These slabs are written before monofonIC's fixing/inversion step: they are unfixed and
not inverted.

`check_unit_256.py` (2026-12-14), against fastPM's nc = 256 fields:
1. **Phases PASS**: on all 4.2e6 shared modes (|k_i| < 128 k_f), fastPM's WhiteNoiseK = -w/|w| of our slabs to 9e-8 (float32), with the
   same axes (Abacus/monofonIC x, y, z = fastPM x, y, z; no conjugation). So fastPM's N-GenIC noise is nested in the mesh like monofonIC's.
2. **Normalisation**: C = 0.99638063 (section 2).
3. **Local f_NL reproduced exactly** (r = 1.000000, amplitude 1.00000; NG/G rms = 1.07% at nc = 256) by:
   - phi(k) = W(k) sqrt(P_Phi(k) / V), W fixed and inverted, P_Phi = (9/25) (2 pi^2 / k^3) A_s (k / k_p)^(n_s - 1), A_s = 2.1352e-9,
     k_p = 0.05 Mpc^-1 = 0.05 / h h/Mpc (0.05 h/Mpc would be 0.65% off in amplitude, distinguishable here);
   - phi truncated to the sphere |k| < k_Nyquist of the mesh before squaring (`kmax_primordial_over_knyquist = 1`: corners removed);
   - Phi(x) = phi(x) + f_NL (phi(x)^2 - <phi^2>) squared on the mesh (aliased; no padding); all output modes kept, corners included;
   - delta(k) = Phi(k) sqrt(C P_table(k) / P_Phi(k)).

To reproduce their 4096^3 field exactly, the non-Gaussian noise must be built on the **4096 mesh** (the sphere cut and the aliasing are
tied to it) and then read by Abacus as white noise: w_NG(k) = W(k) + f_NL [phi^2 - <phi^2>](k) / sqrt(P_Phi(k) / V), so that
delta = w_NG sqrt(P_lin / V) as in fastPM.

**fastPM-exact step in monofonIC** (2026-12-14): worktree `~/monofonic-ngenic-png` (branch `ngenic-png-local` of ~/monofonic, from
`ngenic-k-space-slabs` + the uncommitted slab writer + the new step; uncommitted), binary `build/monofonIC`. Config keys under `[random]`:
`png_fNL_local`, `png_A_s`, `png_n_s`, `png_k_pivot` (Mpc^-1), `png_h`, with `[setup] DoFixing/DoInversion` applied before f_NL and
`k_space_slab_dir` + `k_space_slabs_only = yes` required. Test at nc = 256 (`/flare/Abacus/helenshao/ICs/unitpng_png_test256`,
`check_monofonic_png_256.py`): our slabs = fastPM's WhiteNoiseK to 2e-8 and x sqrt(C P / V) = its LinearDensityK to 5e-7 (f_NL = 0 and 100),
f_NL term alone r = 1.00000000, amplitude 1.000000; everywhere except the Nyquist planes k_i = n/2, where fastPM's N-GenIC fill puts unit
noise and N-GenIC / monofonIC leave zeros (beyond the Nyquist frequency of any Abacus run with N < 4096, and outside the phi sphere).

Aliasing (fastPM) vs padding (Zeldovich-PNG), measured at nc = 256 on this field, in units of the noise mesh's k_Nyquist: padding would
change the f_NL term by 0.03% / 0.3% / 1.7% / 6% / 18% rms at |k|/k_Nyq = 0-0.1 / 0.1-0.25 / 0.25-0.5 / 0.5-0.75 / 0.75-1, i.e. the total
field by <= 0.02% below k_Nyq/2 and 0.2% at 0.75-1. **Decided (Daniel, 2026-12-14): no padding, match fastPM.**

## 4. Our box

N = 3456^3 (Base class, IPS 0.289 Mpc/h; confirmed by Daniel 2026-12-14), CPD 819, 16 capacity nodes, as MuchoUchuu N3456 (~65-70
node-hours each). Two boxes, a +-100 pair with the same phases (Daniel, 2026-12-14: the pair helps diagnose an offset in the amplitude of
the non-Gaussian part): `Simulations/UNITPNG/boxes/AbacusAurora_UNITPNG_fNL100_N3456.par2` (= UNIT-PNG) and `..._fNLm100_N3456.par2`
(each includes `UNITPNG_N3456.def`, `UNITPNG.par2`, this folder's `cosm.def`, and sets its own `ZD_WhiteNoise`). It keeps modes up to 0.84 k_Nyq of the 4096 noise mesh (corners included, as fastPM).

Noise: `/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_fnl100_N4096/` and `..._fnlm100_N4096/` (a config and `pbs_noise_N4096.sh` in
each, 4 nodes debug-scaling, independent). The +100 job first reruns the nc = 256 case on 8 MPI ranks and requires it to equal the
single-rank (fastPM-verified) slabs. Each job writes its 4096^3 W_NG and checks its low-k modes against nc = 256 (for -100: 2 w(0) - w(+100)
from the single-rank tests). `check_pair_N4096.py` (run by whichever job finishes second, or by hand) checks (w+ + w-)/2 = -u/|u| of the
raw seed-1 noise to rounding (the Gaussian part) and prints the rms of (w+ - w-)/2 (the f_NL term) by |k|/k_Nyq. Read with `ZD_WhiteNoiseLayout = "xfast"`.

Outputs (2026-12-17): base.def's MapLog (51 nodes, inherited) and all 11 base.def subsample slices, plus four UNIT-PNG snapshots for
direct comparison: z = 0.98728 (a = 0.5032, the baseline-paper snapshot), and z = 0.19389, 0.66445, 1.71003 (a = 0.8376, 0.6008,
0.3690: the UNIT snapshots best separated from the defaults). 15 slices in total; set in `Simulations/UNITPNG/UNITPNG.par2`.

IC check before production (as MuchoUchuu N3456, job 9176284): the production +100 par2 run z = 99 -> 24 with all particles
(job 9205788, 2026-12-15, 12 min on 16 debug-scaling nodes, exit 0; log: `[external noise] reading .../unitpng_ngenic_seed1_fnl100_N4096/noise/
output_k_space_slab_y.<y>, layout xfast (x fastest), double, N0=4096`; output `/flare/Abacus/helenshao/AbacusAurora_UNITPNG_fNL100_N3456_ICcheck_z24`,
223 GB, to delete after the checks). Scripts and results in `/flare/Abacus/helenshao/ICs/unitpng_iccheck/`. 1/16 of the particles, CIC 512^3.

1. `check_iccheck_unitpng.py` (job 9205909): vs (F) fastPM's own nc = 256 LinearDensityK x D(24)/D(0) and (B) our noise x sqrt(P_lin).
   **Orientation PASS**: best frame particle (x, y, z) = fastPM (x, y, z), no conjugation. **Phases PASS**: r = 1.00000 at k < 0.025,
   0.99997 at 0.025-0.05, 0.99980 at 0.05-0.1, 0.99885 at 0.1-0.2 h/Mpc (MuchoUchuu N3456: 0.99980, 0.99887). **Gaussian amplitude PASS**:
   a = 0.9997-1.0001 at k < 0.1. F and B agree shell by shell (our noise = fastPM's through Abacus). The particles correlate better with
   fastPM's f_NL = 100 field than its f_NL = 0 field (1/r^2 - 1 = 0.00168 vs 0.00212 at |k| < 32 k_f): the f_NL term is there.
   But the 2-template fit delta = a G + c NG gives c = 1.03, 1.21, 1.49, 2.03, 2.92 rising with k.
2. Cause: second-order gravity. delta2 = F2[G, G] is quadratic in the same Gaussian modes as the local template phi^2 and correlates with
   it (r = 0.36-0.56 on fastPM's field), so it leaks into c. Mock (G + NG + 0.7 T2): the 2-template c = 1.01, 1.14, 1.35, 1.72, 2.35, as in the
   data. `check_iccheck_unitpng_d2.py` (job 9206099) adds T2 = EdS delta2 from fastPM's G as a third template: c = 1.018 +- 0.011,
   1.019 +- 0.008, 1.019 +- 0.006, 1.022 +- 0.005 at k < 0.1, 1.05 at 0.1-0.2 (rising beyond: third order, grid), with e = 0.95-0.98.
   Using our 4096^3 f_NL term instead of fastPM's 256^3 one changes nothing (the two agree to 1e-4 at k < 0.2). The remaining ~2% is
   attributed to the template (EdS kernel vs Abacus's LCDM + 2LPT ICs + PLT; e != 1). Abacus's path from the noise to the particles is
   linear and mode by mode, so it cannot scale the f_NL term differently from the Gaussian part at the same k.
   (Bug found by the mock and fixed before the run: fastPM's LinearDensityK has DC = 1, which leaks a linear-in-G piece into delta^2.)
3. Model-free test: the -100 IC check (`UNITPNG_fNLm100_N3456_ICcheck_z24.par2`; analysis `pbs_check_iccheck_m100.sh` ->
   `check_iccheck_pair.py`). In (delta(+) - delta(-))/2 every term even in f_NL (G, delta2[G], ...) cancels exactly; c from the
   half-difference needs no gravity model. Mock (D- = D+ - 2 NG): c = 1.0000 in every shell.
   **Result (job 9207535, 2026-12-15): c = 1 — PASS.** Half-difference vs fastPM's f_NL term: c = 1.005 +- 0.009, 0.994 +- 0.004,
   0.9995 +- 0.003, 0.9997 +- 0.003, 0.998 +- 0.003, 0.997 +- 0.003 in the shells from k = 0.003 to 0.40 h/Mpc; the half-sum gives
   a = 1.0000-0.9964 there and c/a = 0.994-1.005. Against our own 4096^3 f_NL term: same to 0.003. Below 1 only past k ~ 0.4
   (0.98 at 0.4-0.6, 0.94 at 0.6-0.8), tracking a (CIC/interlacing and nonlinear damping at z = 24 act on both parts alike). So the
   ~2% excess in the one-box fit was the delta2 template, not the ICs. Plot: `unitpng_iccheck/plots/iccheck_5_fnl_amplitude.png`.

4. Low-noise re-measurement (2026-12-18; IC-check box rerun as job 9232303, analysis `check_iccheck_full.py`, job 9232417 ->
   `check_iccheck_full_N1024.txt`). All 4.13e10 particles (not every 16th), TSC + interlacing on 1024^3, out to k = 3.2 h/Mpc. Phases and
   amplitude are unchanged below k ~ 0.8 (1/r^2 - 1 = 2e-7, 6e-6, 6e-5, 4e-4, 2e-3 at k = 0.008, 0.02, 0.04, 0.07, 0.15; b^2 = 1 +- 0.1% for
   k < 0.15); above k ~ 0.8 the decorrelation vs the linear field drops by up to 7x (1/r^2 - 1 = 0.21 vs 1.54 at k = 1.2-1.6).
   A Zel'dovich test (256^3 particles displaced from fastPM's own field, measured the same way) shows that the rise of 1 - r below
   k ~ 0.8 is the nonlinear part of a particle density (delta depends nonlinearly on the displacements), not discreteness noise: a linear
   reference cannot have it. Against Zel'dovich particles of our own field (third reference Z; reproduces the test box to 1e-7):
   1/r^2 - 1 = 1e-7 at k < 0.013, 2e-5 at 0.05-0.1, 2e-4 at 0.2-0.4, 9e-4 at 1, 3e-3 at 2.4; b^2 = 1.000 at k < 0.1, rising to 1.025 at
   k ~ 2.5 (N-body growth beyond Zel'dovich). The remainder is 2LPT + evolution from z = 99 to 24. Plots:
   `unitpng_iccheck/plots/adrian/unitpng_iccheck_{phases,amplitude,summary}_full.{png,pdf}` (`make_adrian_plots.py full`).

f_NL set: **+-100 pair** (Daniel, 2026-12-14). +100 matches UNIT-PNG; -100 uses the same fixed, inverted phases. (w+ - w-)/2 isolates
the f_NL term and (w+ + w-)/2 the Gaussian part, so a mismatch with UNIT-PNG can be split into the two (Daniel: an offset in the amplitude
of the non-Gaussian part is worth testing, rather than only comparing an f_NL = 0 run). Still ask Adrian whether they ran f_NL = 0 or -100
with these phases. Note that the inverted +f_NL field is minus the non-inverted -f_NL field (-phi + f (phi^2 - <phi^2>) = -[phi - f (...)]),
so UNIT-PNG is also the paired partner of a non-inverted f_NL = -100 box.

## 5. How the non-Gaussian white noise is made, compared with Charlie's Zeldovich-PNG kernel pipeline

**Ours (fastPM's recipe, one step inside monofonIC).** `~/monofonic-ngenic-png/src/ic_generator.cc`, the `png_fNL_local` block, which runs
right after monofonIC has drawn the NGENIC noise and moved it to k-space, and before the slab dump:
1. u(k): N-GenIC unit Gaussian noise, seed 1, on the 4096^3 mesh (Nyquist planes zero).
2. Fixing and inversion (lines 414-417): W = -u/|u|. Done here because the slab dump comes before monofonIC's own fixing/inversion; the block
   therefore requires `k_space_slabs_only = yes`, so monofonIC stops after the dump and nothing is applied twice.
3. phi(k) = W(k) a(k), a(k) = sqrt(P_Phi(k)/V) with the analytic P_Phi = (9/25)(2 pi^2/k^3) A_s (k/k_p)^(n_s-1), A_s = 2.1352e-9,
   n_s = 0.9667, k_p = 0.05 Mpc^-1; phi = 0 outside the sphere |k| < k_Nyq(4096).
4. phi(x) by inverse FFT, squared in real space on the same 4096^3 mesh (no padding, so the square aliases), mean subtracted, FFT back: q(k).
5. w_NG(k) = W(k) + f_NL q(k)/a(k) for every k != 0 (corners included), DC = 0. Written as k-space slabs.
Zeldovich-MPI then reads w_NG as ordinary external white noise (`ZD_WhiteNoise`), crops it to the Abacus N and multiplies by sqrt(P_lin(k)),
as for any Gaussian noise; its `ZD_f_NL*` keys are metadata only. The f_NL block is ~60 lines and has no intermediate files.

**Charlie's pipeline** (`~/InitialConditions/Zeldovich-PNG-charlie`, commit 91d4139; `docs/png-pipeline.md`, `src/kernel/README.md`):
four steps in three programs with y-slice files in between, (1) the Zeldovich_MPI dump writes phi_G = (3/5) sqrt(P_prim) n from the Abacus
RNG (`ZD_Seed`), (2) `Kernel_MPI` computes K[phi_G] for each shape, (3) `PNG_Combine` writes w = (5/3)/sqrt(P_prim) [phi_G + f_NL K] for any
list of f_NL, (4) Zeldovich_MPI reads w as white noise.

For **local** f_NL the two compute the same thing: Charlie's local kernel is the single term A1 (G = H = J = 1), K = phi_G^2 - <phi_G^2>,
and the combine step is the same "divide back to white noise" as our step 5 (his s(k) = (5/3)/sqrt(P_prim) = our 1/a(k)). The kernel
machinery (terms G(k) phi x H(k) phi with powers of |k|, weighted sums of up to eight terms) exists for the non-local shapes (equilateral,
orthogonal CMB/LSS, the P^(-1/3) variants); local needs none of it, which is why it fits in one step. What differs is everything around it:

| | ours (= fastPM / UNIT-PNG) | Charlie's Zeldovich-PNG |
| --- | --- | --- |
| Gaussian noise | N-GenIC seed 1 (monofonIC NGENIC), 4096^3 | Abacus RNG, `ZD_Seed`, drawn at the Abacus N |
| fixing / inversion | fixed and inverted before squaring | neither (Gaussian amplitudes, no pairing) |
| P_Phi | analytic A_s, n_s, k_p power law | `ZD_Pk_primordial_filename` table (CLASS P_zeta) |
| grid of the square | the 4096 noise mesh, cropped to N afterwards | the Abacus N grid |
| cut on phi before squaring | sphere \|k\| < k_Nyq | DC, Nyquist planes and `ZD_k_cutoff` (sphere at k_Nyq for the default 1) |
| squaring | unpadded (aliased; fastPM) | padded to M >= 3N/2 (alias-free) |
| output mode set | every mode kept, corners included | s = 0 on masked modes: same mode set as a Gaussian run |
| sign convention | Phi = -phi + f_NL (phi^2 - <phi^2>) (inverted Gaussian part) | Phi = +phi + f_NL (phi^2 - <phi^2>) |
| shapes | local only | local, equil, orthoCMB, orthoLSS (+ P^(-1/3) kernels) |
| f_NL values per run | one per monofonIC run | many from one kernel file (`--set local:10,-10`) |

So Charlie's code cannot reproduce UNIT-PNG as it stands: its phases come from the Abacus RNG, and its padding and output mask differ from
fastPM. The one choice Charlie's design bore on was padding; Daniel decided (2026-12-14) to match fastPM, i.e. no padding.
Both pipelines end in the same Zeldovich-MPI white-noise read.

### White-noise sets: one per f_NL value, in both pipelines

Zeldovich-MPI reads one finished white-noise field per run (`ZD_WhiteNoise`), with the f_NL term already in it, so every f_NL value needs
its own set of slabs. For the UNIT-PNG pair that is two sets (513 GB each, 2049 slabs of 4096^2 complex128):

| set | made by | used by |
| --- | --- | --- |
| `/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_fnl100_N4096/noise/` | monofonIC, `png_fNL_local = 100` (job 9205694, 2026-12-15) | `boxes/AbacusAurora_UNITPNG_fNL100_N3456.par2` (= UNIT-PNG) and its IC check |
| `/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_fnlm100_N4096/noise/` | monofonIC, `png_fNL_local = -100` (job 9205726) | `boxes/AbacusAurora_UNITPNG_fNLm100_N3456.par2` |
| `/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_N4096/noise/` | monofonIC, raw NGENIC seed 1 (no fixing, inversion or f_NL) | no box; reference for the checks (W = -u/\|u\|) |

Each monofonIC run redoes the whole chain (NGENIC draw, fixing, inversion, phi, square, add f_NL q/a) for its one f_NL value, about 7 min
on 4 nodes. Nothing is cached between f_NL values; for local f_NL the squaring is too cheap to be worth caching.

Charlie's pipeline also ends with one white-noise set per f_NL value: `PNG_Combine` writes `phi_<shape>_fNL<f>_divided_y.*` for each value
in `--set` (e.g. `--set local:10,-10` gives two sets), and each box points `ZD_WhiteNoise` at its own set (as the pngA boxes do). What it
reuses across f_NL values is the *ingredients*: phi_G (step 1, one per seed) and the kernel K[phi_G] (step 2, one per seed and shape),
which is the expensive step for the non-local shapes. The per-f_NL combine w = s (phi_G + f_NL K) is cheap. So the difference is where
the cache sits (Charlie: phi_G and K on disk, combine per f_NL; ours: recompute per f_NL), not the number of white-noise sets a run reads.

Because f_NL enters linearly for fixed phi, any further value with these phases can be made from two existing sets without rerunning
monofonIC: w(f) = w(0) + (f/100) [w(100) - w(0)], e.g. w(-100) = 2 w(0) - w(+100); w(0) is the f_NL = 0 run (fixed and inverted), or
(w(+100) + w(-100))/2. `check_pair_N4096.py` uses exactly this: (w+ + w-)/2 must equal the fixed, inverted raw noise to rounding.

### Measured: Charlie's construction vs ours on the same Gaussian part (step 1, Daniel 2026-12-15)

`/flare/Abacus/helenshao/ICs/unitpng_charlie/` (job 9207565 built the fields; job 9207587 ran `compare_1500.py` -> `compare_1500.txt`,
`compare_1500_fnl_term.png`, `compare_1500_linear_pk.png`). At N = 1500, the f_NL = +100 white noise built by Charlie's own `Kernel_MPI` +
`PNG_Combine` (91d4139, double) from phi_G = 0.6 sqrt(P_zeta/L^3) x our fixed, inverted seed-1 noise, against ours (the 4096^3 f_NL = +100
slabs cropped to 1500). Variants: c0 = Charlie's default (padded M = 2252, corners zeroed), c0u = unpadded (M = 1500), c1 = padded with
corners kept.

| k [h/Mpc] | NG/G (ours) | f_NL-term amplitude ratio, c0u / c0 / c1 | 1 - r(NG) c0 | linear P ratio - 1 (all) |
|---|---|---|---|---|
| < 0.6 | 0.4-1.2% | 1.0000 | < 1e-5 | < 1.3e-7 |
| 1.1 | 1.3% | 0.9997 / 0.9997 / 0.9998 | 3e-4 | < 1e-7 |
| 2.7 | 1.4% | 0.996 / 0.996 / 0.998 | 4e-3 | < 2e-6 |
| 4.2 | 1.4% | 0.979 / 0.970 / 0.988 | 0.03 | 0.5-1.3e-5 |
| 4.55 (just below k_Nyq = 4.71) | 1.4% | 0.94 / 0.92 / 0.98 | 0.08 | 1-3e-5 |
| 5-7.7 (corners) | 1.5% | zeroed / zeroed / 0.96-0.85 | (c1) 0.04-0.15 | c0, c0u: -1; c1: 2-6e-5 |

- For the padded versions the amplitude ratio equals r(NG): Charlie's f_NL term is our f_NL term minus a piece uncorrelated with it. That
  piece is the coupling to phi modes between k_Nyq(1500) and k_Nyq(4096), which ours squares on the 4096 mesh (as fastPM did for UNIT-PNG)
  and Charlie's 1500 grid never has. Padding vs aliasing (c0 vs c0u) is a smaller effect than that, and corners kept (c1) is closest.
- The field difference is < 1e-4 of w below k = 0.6 h/Mpc and <= 0.6% just below k_Nyq; the linear P(k) changes by <= 3e-5 inside the
  sphere. Zeroing the corners removes all power above k_Nyq (c0, c0u), as in any Charlie-default box.
- Starting both from the same 4096 grid and cutting to k < k_Nyq(1500) would remove the gap on the f_NL term only if the square were done
  on the 4096 grid; the gap measured here is what a box built with Charlie's pipeline at its own resolution would differ by.
- Late-time effect: step 3 (`Simulations/UNITPNG/boxes/*_N1500.par2`). The three boxes are ours, c0 and c1, all with f_NL = +100.
  Matter P(k) is measured from the subP8 particles (750^3) at z = 3, 2, 1, 0.5 and 0. The final measurement (`compare_sims_1500_mesh.py
  2048`) uses TSC + interlacing on a 2048^3 mesh, which is clean to the mesh Nyquist of 6.4 h/Mpc, beyond k_Nyq(1500) = 4.71. The 1024^3
  and 2048^3 interlaced results agree to 1e-5 in the ratios up to k = 3 at z = 0.

  | | k < 0.1 | k = 0.1-1 | k = 2-6 | 1 - r at k = 1 / 5 |
  |---|---|---|---|---|
  | c0 / ours - 1 | < 2.5e-5 | 1e-5 to 5e-4 | z = 0.5-2: +0.06% to +1%; z = 0: +0.01% at 2 to -0.35% at 6 | 3e-4 / 3.5e-2 |
  | c1 / ours - 1 | < 5e-6 | < 3e-5 (z >= 0.5); 3e-4 at z = 0 | < 3e-5 (z >= 2); < 4e-4 (z = 0.5-1); 0.14% at 2 to 0.9% at 6 (z = 0) | 2e-5 / 3e-3 (z = 0) |

  Corners kept (c1) is closest to ours at every z. The c1 difference grows only through non-linear evolution of the small-scale
  f_NL-term difference. Zeroing the corners (c0) changes power and lowers the correlation above k ~ 1 at all z. The construction choice
  does not matter for k < 0.1. At z = 3, P above k ~ 2 is below the subP8 shot noise (2.4 (Mpc/h)^3), so the c0 values there
  (-0.4% at 2-3, +1-2.5% at 4-6) are approximate.
  The first measurement (`compare_sims_1500.py`, CIC on a 1024^3 mesh, no interlacing) agrees with this below k ~ 1. Above k ~ 1.5 it
  was dominated by aliasing at high z: P was 4% too high at k = 1.8 and 3x too high at k = 3 at z = 3, so its c0 ratios there were
  wrong. Plots: `compare_sims_1500_pk_ratio_fresco_N2048.{png,pdf}` (final) and `compare_sims_1500_pk_ratio_fresco.{png,pdf}` (CIC
  1024^3). Numbers: `compare_sims_1500_N2048.txt` / `.npz` (also `_N1024`, and the CIC `compare_sims_1500.txt` / `.npz`).
- The subsample files also hold MapLog MAP records (`is_map = True`), which are halo-centre nodes and not particles. Drop them before
  measuring P(k). Keeping them adds a clustered tracer whose abundance depends on the small-scale structure, which gave a spurious
  uniform P offset of about -5e-4 for c0 (about +1.5e-4 for c1).

## 6. Production boxes vs the public UNIT / PNG-UNIT data at z = 0.987 (2026-12-23)
Data: https://opendata.pic.es/unitsim/ snapshot 97 (a = 0.5032), `UNIT_1Gpc` (f_NL = 0) and `PNGUNIT_1Gpc` (f_NL = +100): 0.5% particle
subsamples and ROCKSTAR halos. Ours: subP8 particles of the +-100 boxes, MAP records dropped. TSC + interlacing, 1024^3 mesh, k <= 3.
There is no lattice offset between the +100 boxes (0.001 Mpc/h per axis).

| k [h/Mpc] | P(+100) / PNG-UNIT | mean P(+-100) / UNIT | P(+100)/P(0) - 1: UNIT | ours (+100 / mean) |
|---|---|---|---|---|
| 0.12 | 1.002 | 1.002 | +0.0042 | +0.0044 |
| 0.44 | 1.004 | 1.003 | +0.0146 | +0.0148 |
| 1.15 | 1.008 | 1.007 | +0.0244 | +0.0253 |
| 2.2 | 1.012-1.014 | 1.010-1.011 | +0.023 | +0.025 |
| 3.0 | 1.013-1.018 | 1.011-1.014 | +0.020 | +0.022 |

- Phases: no decorrelation is detected for k <= 1; 1 - r <= 2.5e-3 (+100) and <= 1.7e-3 (mean field vs UNIT) at k = 3.
- M200b of PNG-UNIT's ROCKSTAR halos re-measured at the same positions in our +100 particles (574,677 halos > 5e12, those inside a larger
  halo dropped): median ours / ROCKSTAR = 1.010 at 7e12, 1.006 at 2e13, 1.004-1.005 above 6e13; 16-84% scatter +-5% falling to +-1%.
  The same code on PNG-UNIT's own particles (> 1e14 only, 0.5% subsample) gives 0.991-1.011, so the method is good to about 1% there and is
  untested below 1e14. This is not a halo mass function of our box: that needs a halo finder run on it.
- Noise: UNIT's subsample is Poisson. PNG-UNIT's is quieter than Poisson for k < 0.2 and has 0.6% more particles (uniform, no duplicates),
  so subtracting 1/n there gives r > 1. Our subP8 is a lattice, so its noise is below 1/n; the UNIT residual bounds it at <= 0.38/n at
  k = 3 and near zero at k ~ 1. The ranges above are that bound. "mean of +-100" stands in for f_NL = 0 and keeps the f_NL^2 term.
- Files: `/flare/Abacus/helenshao/ICs/unitpng_z0p987/` (`compare_unit.py`, `check_noise.py`, `plot_z0p987.py`, `compare_z0p987_fresco.{png,pdf}`; separate
  figures: `plot_z0p987_single.py`, `plots/`).
