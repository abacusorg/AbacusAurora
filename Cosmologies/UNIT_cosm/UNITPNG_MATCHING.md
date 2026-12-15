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
| particles, snapshots | **TBD** |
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

Outputs: **TBD** (UNIT-PNG snapshot redshifts asked of Adrian); base.def defaults until then.

IC check before production (as MuchoUchuu N3456, job 9176284): the production +100 par2 run z = 99 -> 24 with all particles on 16
debug-scaling nodes (~3 node-hours), staged in `/flare/Abacus/helenshao/ICs/unitpng_iccheck/` (par2, list, `check_iccheck_unitpng.py`,
`pbs_check_iccheck.sh`). Particles (1/16, CIC 512^3) vs (F) fastPM's own nc = 256 LinearDensityK x D(24)/D(0): frame search (expected
identity, no conjugation), r, b^2, and a per-shell fit delta = a G + c NG with fastPM's f_NL = 0 field and f_NL term (c = 1: Abacus carries
the f_NL term at fastPM's strength); and (B) the same against our noise x sqrt(P_lin) to |k| = 256 per axis. Mock test (a 512^3 field built
from fastPM's f_NL = 100 field): identity frame, r = 1, a = c = 1 in every shell; the f_NL term is visible (vs the f_NL = 0 field
1/r^2 - 1 = 1e-4 at |k| < 32).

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
