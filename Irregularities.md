# Documentation of irregular AbacusAurora simulations

This file attempts to document irregularities in the production of individual AbacusAurora simulations.

Not included here is documentation of crash-and-restart, as these are usually inconsequential for the user outputs.  The status.log file contains these records, and one must use the latest line for a given step description.  That said, the ASDF headers have the correct mapping of step number to redshift.  Outputs will have been overwritten, as one would want.  Log files are present for the repeated steps; the earlier directories will be called step0123.1, .2, etc.
Checksum files may occasionally have entries for the overwritten files; one should use the last line written for a given file name.

## Unusual timestepping

We note that the AbacusAurora_demiflag_c200_ph410 simulation uses about 10% more timesteps than is typical in the suite. Apparently even at this scale the bigger boxes have more extreme cluster cores that force a smaller time step; we trimmed the value of eta in later big runs to compensate.  This can have a mild effect on MAP behavior.  We therefore ran these sims to provide a study relative to eta=0.25.

- AbacusAurora_emulatorNoLC_c000_ph311_eta02
- AbacusAurora_emulatorNoLC_c000_ph311_eta03
- AbacusAurora_emulatorNoLC_c200_ph310_eta02

## Unusual final redshifts

The following simulations were not completed to the usual FinalRedshift.  In some cases this was because we had exhausted the MapLog capacity and needed to tie off the simulation.  This happened more often with higher particle resolution simulations; we think that whether we could get to z=0 for these sims depends on the luck of whether the biggest cluster in the simulation overflowed the MapLog capacity.  It also happened for simulations with high sigma8 and/or high MG_mu0.

In other cases, the bundle of simulations crashed just before a simulation finished, and we opted to tie it off expeditiously.

- AbacusAurora_emulatorslim_c238_ph310/status.log:      1129 z=0.0800  
- AbacusAurora_emulatorslim_c337_ph310/status.log:      1311 z=0.0900  
- AbacusAurora_emulatorslim_c330_ph310/status.log:      1261 z=0.180  
- AbacusAurora_emulatorslim_c351_ph310/status.log:      1258 z=0.180  
- AbacusAurora_emulatorMAP_c131_ph310_m048/status.log:   942 z=0.213  
- AbacusAurora_rockV2_c000_ph390_n1200/status.log:       916 z=0.250   
- AbacusAurora_rockV2_c000_ph390_n1600/status.log:      1010 z=0.297  
- AbacusAurora_highemulator_c000_ph310/status.log:       956 z=0.730  

## MAPs at the maximum recorded multiplicity

MAP multiplicity is stored in 18 bits, so the largest value is 262,143 particles
(about 5.6e13 Msun/h in the sims below). When a MAP grows past that, its recorded
multiplicity stays at 262,143 while it keeps absorbing particles. A multiplicity of
exactly 262,143, in the MapLogs or the subsamples, should be read as a lower limit.
The particles are still in the simulation; only the recorded MAP mass is too low. These sims were resumed from a checkpoint with new build 01d772f0, which allows the overflow without aborting. 

One can check the total multiplicity of all MAPs (`total_MAP_mass`) versus number of particles that belong to a MAP (`total_unshadowed_DM`) by looking in the state file at the last step, which is inside the archived log zip of each simulation. `total_unshadowed_DM - total_MAP_mass` gives the missing particles, which are recorded in the table below for the affected simulations. Note that `total_unshadowed_DM` plus the unattached particles (N_singlets) must equal the total of PPD^3.

| Simulation | first capped | capped MAPs at z=0 | particles not counted at z=0 |
|---|---|---|---|
| AbacusAurora_FLAMINGO_D3A_N5000      | z=0.59 | 42 | 1,765,168 |
| TNG300_1512_wn1512_camb_z99_PLT_2LPT | z=0.14 | 1  | 20,602 (7% of that MAP) |
| AbacusAurora_COLIBRE_N2000           | z=0.05 | 1  | 2,041 (0.8% of that MAP) |

For D3A_N5000 the missing mass averages 14% of the true mass per capped MAP; the count
of capped MAPs is 1 at z=0.5, 8 at z=0.3, 18 at z=0.2 and 31 at z=0.1.

MTNG_A_N3696 will join this table. It hit the cap at z≈0.446.

## Irregular handling of derivative files

These sims in parfiles_D2 were run with Derivatives that were generated at run-time, not the usual set of pre-generated files.  The irregularity is that they were being generated 8-fold in parallel, so the files were overwriting.  But comparing to the usual files, the values in the files seemed fine.

- AbacusAurora_emulatorslim_c291_ph310.par2
- AbacusAurora_emulatorslim_c292_ph310.par2
- AbacusAurora_emulatorslim_c293_ph310.par2
- AbacusAurora_emulatorslim_c294_ph310.par2
- AbacusAurora_emulatorslim_c295_ph310.par2
- AbacusAurora_emulatorslim_c296_ph310.par2
- AbacusAurora_emulatorslim_c297_ph310.par2
- AbacusAurora_emulatorslim_c298_ph310.par2

## Missing final timestep in history.asdf and log file

The following 4 sims were finished, we believe correctly, but didn't complete the epilogue of the final timestep, perhaps because of a DAOS problem, before the job timed out.  As a result, the timings for the last time step are not in the history.asdf file, nor are the last step's logs available.  But we believe the MapLogs and subsamples are correct, so we accepted the sims:
- AbacusAurora_emulatorslim0p5_c110_ph312
- AbacusAurora_emulatorslim0p5_c271_ph311
- AbacusAurora_emulatorslim0p5_c282_ph313
- AbacusAurora_emulatorslim0p5_c287_ph313

## Incomplete emulator trio for c146 

We did not run emulatorslim_c146; we did run the two emulatorslim0p5_c146 versions by mistake.  We had intended to omit c146, but the two sims we ran are valid sims.

## MapForest overflow

A few simulations have the status.log message: "the MapForest overflow partition passed MapForest_Overflow_Before_Halt".  This is harmless for end users; we restarted these simulations and expect no data corruption.

## Rerun sims

Two simulations are reruns due to unrelated mistakes from which we offer the lemonade of exposing the (imperfect) repeatability of AbacusAurora simulations:

- AbacusAurora_emulatorslim_c000_ph310_rerun -- this is a repeat of AbacusAurora_emulatormax_c000_ph310, with less verbose outputs.
- AbacusAurora_emulatorslim_c000_ph301_rerun -- a repeat of AbacusAurora_emulatorslim_c000_ph301

## Simulations with the MAP Teleportation bug.

Any simulations in AbacusAurora.v1 or AbacusAurora.v1a, particularly those with names "emulmax", "emulmed", "emulslim", "emulslim0p5", "small", and "smallMAP", were run before the MAP teleportation bug was found and fixed.  This indexing bug causes MAPs that are undergoing accretion or merging to jump 1 cell (about 1 Mpc/h), usually in y but sometimes in z, if a rare condition was met.  While this condition itself only happens 1e-5 of events, a given MAP has a 0.1% chance of suffering the bug.  The dark matter evolution in the simulations is unaffected by the bug.  Users must consider whether this bug is acceptable for their application.

The following emulmed sims were in progress when the bug was discovered, but had gotten far enough to be deemed possibly useful.  We ended them early, between z=0.31 and 0.45.  These simulations are in AbacusAurora.v1a; there is no other difference between these and the v1 set.

- AbacusAurora_emulmed_c132_ph300/status.log:   868 z=0.310  
- AbacusAurora_emulmed_c000_ph301/status.log:   887 z=0.350  
- AbacusAurora_emulmed_c001_ph302/status.log:   844 z=0.350  
- AbacusAurora_emulmed_c002_ph301/status.log:   897 z=0.350  
- AbacusAurora_emulmed_c002_ph302/status.log:   899 z=0.350  
- AbacusAurora_emulmed_c101_ph300/status.log:   885 z=0.350  
- AbacusAurora_emulmed_c102_ph300/status.log:   894 z=0.350  
- AbacusAurora_emulmed_c103_ph300/status.log:   870 z=0.350  
- AbacusAurora_emulmed_c104_ph300/status.log:   888 z=0.350  
- AbacusAurora_emulmed_c134_ph300/status.log:   903 z=0.350  
- AbacusAurora_emulmed_c113_ph300/status.log:   848 z=0.390  
- AbacusAurora_emulmed_c000_ph302/status.log:   840 z=0.420  
- AbacusAurora_emulmed_c105_ph300/status.log:   836 z=0.420  
- AbacusAurora_emulmed_c135_ph300/status.log:   856 z=0.450  

It is possible that some simulations were finished with the post-bug-fix code; this needs to be checked.

## Older equil and orthoCMB kernels


The first set of equilateral and orthogonal (CMB) non-Gaussian simulations was run with an early version of the kernels used to generate the initial conditions.  Those kernels are exact only for a scale-invariant primordial spectrum, n_s=1, whereas our cosmology has n_s=0.9649.  As a result, the primordial bispectrum in these simulations differs slightly from the intended template.  We corrected the kernels before running the later simulations.

The size of the error depends on the shape.  For equil, it is small: the median error in the bispectrum is about 0.2%, and we expect less than a 0.5% effect on the scale-dependent bias.  For orthoCMB, it is more noticeable: the median error is about 4%, and we expect the scale-dependent bias to be about 4-7% too large.  The local simulations are not affected.

These 8 simulations used the original kernels:

- AbacusAurora_large_c000_ph430_pngequil_p150
- AbacusAurora_large_c000_ph430_pngequil_m150
- AbacusAurora_large_c000_ph430_pngequil_p50
- AbacusAurora_large_c000_ph430_pngequil_m50
- AbacusAurora_large_c000_ph430_pngorthoCMB_p75
- AbacusAurora_large_c000_ph430_pngorthoCMB_m75
- AbacusAurora_large_c000_ph430_pngorthoCMB_p25
- AbacusAurora_large_c000_ph430_pngorthoCMB_m25

Simulations with names ending in "_psk" used the corrected kernels, and we recommend these when the exact amplitude or shape matters.  We did not repeat all of the original f_NL values: the corrected set has equil at f_NL=+-300 and orthoCMB at f_NL=+-150 and +-75.  Only orthoCMB +-75 was run with both kernels.  The original simulations are otherwise valid, and we have kept them in the suite.

## ZD_f_NL in the headers

- 12.288 Gpc/h boxes: the header says +-5, but the noise was combined at +-5.09. It was made for a different box and cosmology, so 5.09 there gives an effective +-5.
- Parity sims (when finished): +-8.62e6 and +-4.31e6 correspond to g = +-5e6 and +-2.5e6 in Sijin's convention.