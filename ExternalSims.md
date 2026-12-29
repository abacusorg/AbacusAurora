# Documentation of AbacusAurora simulations matched to external simulations

This file describes the AbacusAurora simulations that were designed to match simulations from other groups, and gives our recommendations on how to compare to them.

In most cases we matched the initial phases, the cosmology, and the linear power spectrum of the external simulation, but we did not try to match its initial conditions particle by particle.  Our boxes use the usual AbacusAurora initial conditions, starting at z=99 with 2LPT and the particle linear theory (PLT) corrections.  One should therefore expect the density fields and halos to match, but not the individual particle positions.

This is intended as a summary.  The full details, including the exact inputs and the validation tests, are in the MATCHING.md files that are linked in each section.  Problems in the running of individual simulations are described in [Irregularities.md](Irregularities.md).

## FLAMINGO: matching the linear power spectrum

Details: [FLAMINGO_MATCHING.md](Cosmologies/FLAMINGO_cosm/FLAMINGO_MATCHING.md), sections 1, 2, and 4; section 10 for c302-c308.

Our first attempt to match FLAMINGO used the standard AbacusAurora CLASS settings.  We found that the BAO amplitude in the resulting linear power spectrum was about 0.5% larger than in FLAMINGO.  About 70% of this comes from the choice of recombination code: our standard settings use the 2011 version of HyRec, while FLAMINGO used RECFAST.  Most of the remainder comes from the CLASS precision settings.  The version of CLASS does not matter.

We therefore have two sets of cosmologies with identical cosmological parameters, differing only in the CLASS settings:

- c202-c208 use the FLAMINGO settings.  These are the ones to use when comparing to FLAMINGO.
- c302-c308 use the standard AbacusAurora settings.  These are the ones to use when comparing to the rest of the AbacusAurora suite.

The order is the same in both sets: Planck, PlanckNu0p12Var, PlanckNu0p24Fix, PlanckNu0p48Fix, PlanckNu0p24Var, D3A, LS8.  The c302-c308 simulations have "AbacusCLASS" in their names.

## Number of massive neutrino species

Details: [FLAMINGO_MATCHING.md](Cosmologies/FLAMINGO_cosm/FLAMINGO_MATCHING.md), section 3; the cosmology table is in [Cosmologies/README.md](Cosmologies/README.md).

A given total neutrino mass can be placed in one massive species or divided among several, and this choice changes the linear power spectrum.  The FLAMINGO PlanckNu simulations divide the mass equally among 3 species, whereas the FLAMINGO D3A, Planck, and LS8 simulations have a single 0.06 eV species.

Our original versions of c202-c206 put all of the mass in one species and had slightly rounded parameters.  For PlanckNu0p24Fix, this made the linear power spectrum too low by up to 1.7% at k>0.3 h/Mpc.  We replaced these cosmologies in November 2026, and the old versions are kept in Cosmologies/obsolete_c202-c206.  Any simulation run with the old versions should not be used for a precise comparison to FLAMINGO.

The same choice arises in our own emulator grid.  The following cosmologies place 0.12 or 0.24 eV in a single species, and each has a partner with the same total mass in 3 equal species:

| Total mass | 1 species | 3 species |
|---|---|---|
| 0.12 eV | c211 | c262 |
| 0.24 eV | c212 | c263 |
| 0.12 eV | c214 | c264 |
| 0.24 eV | c215 | c265 |
| 0.12 eV | c217 | c266 |
| 0.24 eV | c218 | c267 |

Each pair is matched in theta_s and in sigma8_cb, so that the pair isolates the effect of the number of species.

## How to compare to FLAMINGO

Details: [FLAMINGO_MATCHING.md](Cosmologies/FLAMINGO_cosm/FLAMINGO_MATCHING.md), sections 5 and 7.

We recommend comparing to the FLAMINGO m8 simulation rather than to m10.  The m10 simulation is low in power by about 1-2% at k=0.3-1 h/Mpc relative to m8, which we attribute to its own mass resolution.  This can easily be mistaken for an excess of power in Abacus.  Our 1800^3 test of the D3A cosmology agrees with m8 to about 0.1% for k<1 h/Mpc.

Three other points may be useful:

- All of the FLAMINGO 1 Gpc boxes have the same initial phases, so our boxes match the phases of all of the cosmology variations, not only D3A.
- The x and z axes are swapped in our FLAMINGO boxes relative to theirs.  This has no effect on statistics such as the power spectrum, but one must swap the axes before comparing individual halos or density fields.
- Abacus treats neutrinos as a smooth component and does not include radiation in the growth of structure.  When normalized at z=1, our power at k=0.05-0.1 h/Mpc is low by about 0.35% at z=12, decreasing to less than 0.1% by z=2.

The largest MAPs in AbacusAurora_FLAMINGO_D3A_N5000 reached the maximum recorded multiplicity; see [Irregularities.md](Irregularities.md).

## MuchoUchuu

Details: [MUCHOUCHUU_MATCHING.md](Cosmologies/MuchoUchuu_cosm/MUCHOUCHUU_MATCHING.md), section 6 for the validation.

The main MuchoUchuu simulations use the seed 63067:

- AbacusAurora_MuchoUchuu_N3456
- AbacusAurora_MuchoUchuu_N1500_v2

The MuchoUchuu team provided halo catalogs for a different realization, with seed 53099.  We ran that seed as well, in order to test that we were reproducing the phases correctly:

- AbacusAurora_MuchoUchuu_seed53099_N3456
- AbacusAurora_MuchoUchuu_seed53099_N1500

The test was done with the N1500 box and was successful.  At z=0, the halos above 1e13 Msun/h have a correlation coefficient of about 0.97 with our matter field at k<0.05 h/Mpc, and the 2000 most massive halos are typically within 1 Mpc/h of a density peak in our box, compared to 5.6 Mpc/h for random positions.  The results at z=1.03 are similar.  The axes have the same orientation as in MuchoUchuu.

We have not compared the seed 63067 simulations to halo catalogs directly.  We rely on the fact that the two seeds were generated in the same way.

## Uchuu

Details: [UCHUU_MATCHING.md](Cosmologies/Uchuu_cosm/UCHUU_MATCHING.md), section 1 for the phase check.

AbacusAurora_Uchuu_N3000 matches the box size, cosmology, and linear power spectrum of Uchuu, but it does not match the phases.  We generated the phases from the published Uchuu seed using the standard 2LPTic random number generator, but the Uchuu team had modified that generator.  The simulation was run before we were able to test this.  When we later compared our phases to the public subsample of the Uchuu initial conditions, we found a correlation of only 0.05, which is consistent with no match.

This simulation is therefore valid as an independent realization of the Uchuu cosmology, and can be used for statistical comparisons.  It should not be used to compare individual halos or structures to Uchuu.

## Still to be documented

The following simulations are also matched to external simulations, and we still need to describe the choices that were made.

- TNG300: the linear power spectrum is described in [tng_planck2015/README.md](Cosmologies/tng_planck2015/README.md), and the setup is in Simulations/TNG300/TNG300.def.
- MTNG: the setup and the phase tests are described in Simulations/MTNG/MTNG.def.
- COLIBRE: the setup is described in Simulations/COLIBRE/COLIBRE.par2.
- UNIT-PNG: see [UNITPNG_MATCHING.md](Cosmologies/UNIT_cosm/UNITPNG_MATCHING.md).
- BigUchuu: the setup is described in Simulations/BigUchuu/BigUchuu.par2.
