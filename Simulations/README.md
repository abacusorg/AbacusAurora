# AbacusAurora Simulations

The AbacusAurora suite is large and multi-faceted.  Here we try to outline the major features, but further description will be in our journal papers.

## Key data products

The simulations produce 3 direct data products:

- MapLogs: these report the full binary merger tree and environmental history of all of the MAPs in the simulation, as well as where every MAP crosses the lightcones.  This is the primary mechanism to assign galaxies to the simulation.
- TimeSlice particle subsample: these are the 1-in-8 (P8) or 1-in-64 (P64) subsample of the dark matter, taken evenly in the Lagrangian space to reduce large-scale shot noise
- LightCone particle subsample: these are the subsample of DM along the lightcones.

As these direct files are over 3 PB, they are then further processed to produce more compact user-facing products.

## Particle resolutions

The suite uses 3 dark-matter particle resolutions:

- Base resolution: An interparticle spacing of 271.2 comoving kpc/h, about 50 particles per cubic Mpc/h, making a particle mass of about 1.75e9 Msun/h for c000 (and mild differences in other cosmologies).  The Plummer-equivalent force softening is 6.8 kpc/h PROPER, capping at z>5 at 40.7 kpc/h comoving.  

- Large resolution: An interparticle spacing of 666.6 comoving kpc/h, 3.375 particles per cubic Mpc/h, about 15 times coarser in mass than the base resolution, so that the particle mass is 2.6e10 Msun/h.  The Plummer-equivalent force softening is 22.2 kpc/h PROPER, capping at z>3.5 at 100 kpc/h comoving.

- High resolution: This is 8x finer than the base resolution, making the particle mass around 2.2e8 Msun/h.   The Plummer-equivalent force softening is 2.7 kpc/h PROPER, capping at z>6.5 at 20.3 kpc/h comoving.

The major suites are in base and large resolution; we provide high resolution for comparison to hydrodynamic simulations and for consideration of finer-scale MAP behavior.

## Flagship Simulation

The centerpiece of the suite is the Flagship simulation, 50 trillion particles in 10 Gpc/h at base resolution.  The simulation includes 65 different light-cone origins, and it has enough volume to be cut into many smaller pieces to estimate covariances on complex statstics.

## DemiFlag and other major simulations

We did six simulations at one-half of the Flagship box scale, 6.3 trillion particles in 5 Gpc/h at base resolution.  These have 8 or 9 light-cones.
The c200 simulation has more extensive outputs, as it was a scaling test for the flagship simulation.  
With four cosmologies, these provide a large volume to suppress statisical noise and estimate errors, separate from c000; this is akin to the secondary cosmologies in AbacusSummit.
Further, two of these simulations have local-type primordial non-Gaussianity, providing an opportunity to study these behaviors with lower mass tracers than the large resolution will allow.  All of these simulations are phase-matched, so the comparisons between them can have very small sample variance.

In collaboration with the Uchuu team, we produced a phase-matched copy of the BigUchuu simulation, 3.1 trillion partices in 4 Gpc/h at base resolution.  While this is being done primarily for comparison of MAPs to the subhalo methods of Uchuu, this simulation could provide similar science opportunities to the DemiFlag examples at a 5th cosmology.

We also did a one-third scale simulation, 1.86 trillion particles in 3.333 Gpc/h in c000.  Because this simulation is only 4% of Flagship volume but not phase-matched to anything else, it is of limited utility but might be useful as a testing box separate from Flagship.

## The emulator suite

We ran a large number of base-resolution simulations of 4480^3 particles in 1.215 Gpc/h boxes, covering a wide range of cosmologies and MAP hyperparameters.  This is intended to provide careful interpolation across cosmologies.

In most cases, we ran a trio of boxes for each cosmology: 1 to z=0 and 2 to z=0.5.  The concept is that the cosmological volume at low redshift is small enough that the sample variance cancellation of a single phase-matched simulation would likely suffice, but at higher redshift, our observational surveys could exceed the precision that one box could provide.  We therefore triple that higher redshift volume.  In detail, the two z=0.5 simulations did not use the same two initial seeds, but instead cycled among 6 choices.  If the dependence of a cosmological observable is smooth with cosmological parameters, we hope that this will effectively give a 6x volume advantage on these interpolations, rather than merely 2x.

These base-resolution simulations differ in their output volume.  They all share the same lightcones and timeslice epochs, so the MAP utility is unchanged, but the sampling of the dark matter is higher in only a few, as we tried to conserve disk space.

The emulator suite provides variations in omega_c, omega_b, n_s, sigma_8, n_s, w_0, w_a, mu_0, and neutrino mass.

Some simulations are repeated with changes in the MAP hyper-parameters in order to provide a sense of how these choices affect cosmological observables.  

In addition to this base-resolution, we provide a second emulator suite at large resolution.  These boxes are 27 billion particles in 2 Gpc/h, evolved to z=0.2.  The white noise phases are identical to the AbacusSummit ph000 box, so results can be compared to those boxes, which had finer dark matter resolution.  This suite provides 371 boxes, including 169 cosmologies and 192 MAP variations.

## The primordial non-Gaussianity suite

We explored a wide variety of non-Gaussian initial conditions: local, equilateral, orthoLSS, orthoCMB, spin-2 coupled, cosmological collider, and parity-violating models.  Aside from the two DemiFlag scale sims above, these were done at large resolution, mostly in boxes of 12000^3 particles in 8 Gpc/h.  Each has 8 light cones origins, with varying maximum redshifts.  We ran opposing signs of fNL, so that the non-Gaussian signatures can be extracted with lower sample variance.  These are all phase-matched, and we ran the Gaussian case with the default cosmology, but also with one case of inverted phases to isolate second-order bispectrum effects from gravitational structure formation and two cases with +-2% in sigma_8.

For the case of local-type, we also ran 3 larger boxes, 6.3 trillion particles in 12.3 Gpc/h, with fNL = -5, 0, and +5.  These boxes have 16 light cones, and we note that the Gaussian box may be particularly useful for cosmological predictions of massive tracers.

## Additional MAP hyperparameter variations

We provide a more extensive set of MAP hyperparameter variations in a set of 73 boxes of base resolution that are 500 Mpc/h each.

## Phase-matched views of external simulations

In order to provide more detailed comparisons to external simulations, particular hydrodynamical galaxy formation simulations, we worked with those teams to produce dark matter simulations of their initial conditions.  In detail, we used the same white-noise phases, but otherwise used AbacusAurora's procedures to produce a displaced set of particles from a lattice.  In doing so, we intend that one can compare dark matter and MAPs in the "AbacusAurora" view to the dark matter, halos, and galaxies of these external methodologies.  

We pay particular attention to the FLAMINGO suite, as this suite uses the delta-f method for massive neutrinos, clearly more accurate than our Abacus treatment.  Although we expect the differences are small for light masses, we expect that these comparisons will be important to calibrate the impact of massive neutrinos on lensing and galaxy clustering.

For hydrodynamic galaxy formation, in addition to FLAMINGO, we have run COLIBRE, MilleniumTNG, and TNG300.  These were run at both base and high resolution.

To provide comparison to the Uchuu suite, in addition to BigUchuu discussed above, we ran a large-resolution version of the 2 Gpc/h Uchuu box and a base-resolution version of one of the 1 Gpc/h Muchu-Uchuu simulations.  

To provide comparison to the UNITPNG suite, we ran one 1 Gpc/h box.

We are grateful to all of these teams for their help in providing their initial phases and in supporting this comparison effort!  We remind that even simple dark matter simulations embed important choices in their initial conditions, dark matter evolution, halo finding, and galaxy assignment, and these choices can present a systematic error in model predictions.


