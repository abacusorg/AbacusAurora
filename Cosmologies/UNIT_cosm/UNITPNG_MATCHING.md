# UNIT-PNG-matched box: cosmology, linear input and white noise

Provenance of the AbacusAurora run matched to the UNIT-PNG 1 Gpc/h boxes. DRAFT 2026-12-11. Items marked **TBD** are not yet known.

## 1. What UNIT-PNG did

Source: Santi Avila and Adrian Gutierrez Adame (Slack, 2026-12-11).

| | UNIT-PNG |
| --- | --- |
| box | 1000 Mpc/h |
| N-body code | L-Gadget2 |
| IC code | fastPM, 2LPT, first snapshot written at z = 99 (used as the L-Gadget2 ICs) |
| white noise | N-GenIC's generator (fastPM uses N-GenIC; assumed unmodified), **seed 1**, mesh **4096**, no k-cut |
| fixing / pairing | fixed amplitudes and inverted phases ("should just be multiply by -1"); **TBD**: is the Gaussian part flipped before f_NL (Phi = -phi + f_NL phi^2) or the final Phi? |
| PNG | local, **f_NL = 100**; **TBD**: sign convention, A_s / pivot used for the primordial amplitude, truncation of phi before squaring |
| cosmology | Omega0 0.3089, OmegaLambda 0.6911, OmegaBaryon 0.048206, HubbleParam 0.6774, sigma8 0.8147, ns 0.9667 |
| linear P(k) | `Planck2015Table4LastColumn_matterpower.dat` (k [h/Mpc], P [(Mpc/h)^3], 728 rows, Delta ln k = 0.02, k = 1e-4 .. 206 h/Mpc) |
| particles, snapshots | **TBD** |

## 2. Linear P(k)

The table integrates (top hat, R = 8 Mpc/h) to sigma_8 = 0.8162, 0.18% above the quoted 0.8147; its large-scale slope is 0.966 (= ns).
**TBD**: whether fastPM renormalised it to 0.8147 (P x 0.9963) and that the table is at z = 0. `cosm.def` reads it unchanged at z = 0.
Same Planck 2015 cosmology as Uchuu (`../Uchuu_cosm`), but a different spectrum: UNIT / Uchuu P = 1.039 at k = 1e-3, 1.027 at 1e-2,
1.005 at 0.05, 0.997-0.999 at 0.1-3 h/Mpc.

## 3. Our white noise

Raw N-GenIC Gaussian noise from monofonIC's NGENIC plugin (`~/monofonic-ngenic`, k-space slab writer), seed 1, GridRes 4096, BoxLength 1000:
`/flare/Abacus/helenshao/ICs/unitpng_ngenic_seed1_N4096/noise/output_k_space_slab_y.{0..2048}` (config and PBS script in that directory,
job 9190665). The slabs are written before monofonIC's fixing/inversion step, so fixing (|w| = 1) and inversion (x -1) are applied
downstream, before the local f_NL step (the Zeldovich-PNG dump/kernel/combine pipeline, which needs an option to read this noise instead
of drawing its own from ZD_Seed).

**TBD**: phase check against a UNIT-PNG product (white noise on a coarse grid, or a z = 99 snapshot subsample with particle IDs).
