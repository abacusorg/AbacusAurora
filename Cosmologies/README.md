# AbacusSummit/Cosmologies

This directory contains the specification of the Cosmologies and the CLASS
parameters that they define.

We have given the cosmologies numbers, so that the simulations will refer to c123.
Cosmology enumeration is consistent between AbacusSummit and AbacusAurora; cosmologies new to AbacusAurora start their numbering with c200.
To our knowledge, any differences between the versions of CLASS then and now are well below the detectable level.

The cosmologies and their parameters are enumerated in this file, which we parse to 
make the CLASS input files and parameter files.

We start with an orientation about the cosmologies from the AbacusAurora point of view.  Discussion regarding AbacusSummit can be found in that documentation.

1) AbacusAurora is built around the primary cosmology (c000), which is the same as that of AbacusSummit.  This is a Planck2018 LCDM version, specifically the mean of base_plikHM_TTTEEE_lowl_lowE_lensing.  This cosmology has the flagship simulation (50 trillion particles in a 10 Gpc/h box) and numerous other realizations and MAP hyperparameter variations.

2) There are seven secondary cosmologies, c200 (best-fit DESI w0wa), c201 (best-fit DESI high-tau), c001 (WMAP), c002 (thawing dark energy), c004 (low sigma8), c116 (high sigma8), and c210 (best-fit DESI LCDM).  Best-fit DESI refers to the DR2 BAO results, with CMB and Dovekie SNe.  The first six of these have extra emulator simulations, while c200, c201, and c200 all have DemiFlag simulations (6.3 trillion particles in 5 Gpc/h boxes).

3) There is a linear derivative grid (c100-c115) that provides 8 matched pairs, with small positive and negative steps
in an 8-dimensional parameter space.  We also note that the secondary cosmologies c004 and c116 are another matched pair in sigma8, larger than the c112 and c113 pairing.

4) There is a linear derivative grid (c100-c116) that provides 8 matched pairs, with small positive and negative steps
in the AbacusSummit 8-dimensional parameter space, plus one additional simulation that is the high-sigma8 partner to the low-sigma8
secondary cosmology.  Further matched pairs are available in c220..225, with steps in theta_* and a larger step in omega_b.

5) There is a larger emulator grid (c230..261) that provides coverage of a 5-dimensional LCDM parameter space, varying
omega_c, n_s, sigma_8bc, theta_*, and omega_b.  This is done with points on two hyperspheres, particularly using 24 point for variations in omega_c, n_s, sigma_8, and theta_*, varying two at a time.  This method provides additional opposing pairs around c000.

6) There is an emulator grid (c270..298) that provides coverage of evolving dark energy, using the w0wa model.  Like AbacusSummit, we parameterize this with a w_pivot at a=0.75 and w_a.  c270..290 are a simple lattice in this space, while c291..298 provide paired offsets in omega_c, n_s, sigma_8, and theta_* around c200 (w0=-0.824, wa=0.641).
We then reprise c147..c160 from AbacusSummit to provide general variations in a 6-d w0waCDM space (varying omega_b, but fixing theta_*).

7) There is a grid of modified gravity simulations using the mu_0 model, in which the force of gravity on the perturbations is rescaled as 1+mu_0 Omega_DE(z)/Omega_DE(z=0).
In our simplified treatment, there is no small-scale screening, so halo sizes will contract or dilate at low redshift, as the large-scale modification enters.  This may not be realistic for small-scale weak lensing or galaxy clustering.  The grid is based on a lattice of mu_0 values, holding A_S fixed, and then adding variations in A_S at each.
c310..330 uses LCDM for the background cosmology; c331..361 use the DESI best-fit w0wa for the background cosmology.

8) There are a number of variations in massive neutrinos, all using LCDM.  These include seven cosmologies from FLAMINGO (c202..c208) with their CLASS settings, and then repeated (c302..308) with our AbacusAurora choices for CLASS.  We then also include variations around c000, changing the neutrino masses and sigma8: c019..020, c211..218, c262..268, c300..301.

9) There are various other LCDM-varient cosmologies to match to the choices of other external simulations.  We also repeat the c003 N_eff secondary cosmology from AbacusSummit.

10) c209 provides a no-wiggle version of c000, to isolate the effects of the acoustic peak.

In total, there are 177 different cosmologies with AbacusAurora emulator boxes, plus 12-15 for matching to external simulations.
This doesn't include the many forms of primordial non-Gaussianity explored in the suite, all for c000.

Further details are below the table.

-------

All cosmologies use tau=0.0544.  Most use 60 meV neutrinos, omega_nu = 0.00064420, scaling from z=1.
We use HyRec, rather than RecFast.
**Exception: the FLAMINGO-matched cosmologies c202-c208 do not follow these defaults** (no reionization, RECFAST, FLAMINGO's precision, N_eff = 3.044, three degenerate neutrinos for the massive-neutrino models); see "FLAMINGO-matched cosmologies" below. c302-c308 have the same parameters as c202-c208 but the standard settings above.

CLASS is run with the pk_ref.pre precision choices, unless the name ends with \_fast, in which case we use the defaults.
There was one case where CLASS underflowed an integration tolerance with the pk_ref precisions; we reverted to pk_permille.pre
for this.

Remember that Omega_m = (omega_b+omega_cdm+oemga_ncdm)/h^2.

We output five redshifts from CLASS, z=0.0, 1.0, 3.0, 7.0, and 49, which are called z1,z2,z3,z4,z5.

We use the CDM+Baryon power spectrum at z=1 (z2_pk_cb) and scale back by D(z_init)/D(1) 
to define our matter-dominated CDM-only simulation IC.  The growth function includes the
neutrinos as a smooth component.

| root               | notes                                                                | omega_b | omega_cdm | h      | A_s       | n_s    | alpha_s | N_ur   | N_ncdm | omega_ncdm | w0_fld | wa_fld | sigma8_m | sigma8_cb | mu_0  |
| ------------------ | -----                                                                | ------- | --------- | ------ | --------- | ------ | ------- | ------ | ------ | ---------- |------- | ------ | -------- | --------- | ----- |
| abacus_cosm000     | Baseline LCDM, Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing mean | 0.02237 |  0.1200   | 0.6736 | 2.0830e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.807952 | 0.811355  |   0.0 |
| abacus_cosm001     | WMAP9+ACT+SPT LCDM, Calabrese++ 2017                                 | 0.02242 |  0.1134   | 0.7030 | 2.0376e-9 | 0.9638 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.776779 | 0.780222  |   0.0 |
| abacus_cosm002     | wCDM with thawing model w0 = -0.7, wa = -0.5                         | 0.02237 |  0.1200   | 0.6278 | 2.3140e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -0.7   | -0.5    | 0.808189 | 0.811577  |   0.0 |
| abacus_cosm003     | Neff=3.70, from base_nnu_plikHM_TT_lowl_lowE_Riess18_post_BAO        | 0.02260 |  0.1291   | 0.7160 | 2.2438e-9 | 0.9876 | 0.0     | 2.6868 | 1      | 0.00064420 | -1.0   | 0.0    | 0.855190 | 0.858583  |   0.0 |
| abacus_cosm004     | Low sigma8_matter = 0.75, otherwise Baseline LCDM                    | 0.02237 |  0.1200   | 0.6736 | 1.7949e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.749999 | 0.753159  |   0.0 |
| abacus_cosm009     | * Baseline LCDM with massless neutrinos matching omega_cb & sigma8_cb  | 0.02237 |  0.1200   | 0.6736 | 2.0417e-9 | 0.9649 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.811362 |0.811362  |   0.0 |
| abacus_cosm010     | * AbacusCosmos Planck LCDM cosmology                                   | 0.02222 |  0.1199   | 0.6726 | 2.100e-9  | 0.9652 | 0.0     | 3.04   | 0      | 0.0        | -1.0   | 0.0    | 0.823630 |0.823630  |   0.0 |
| abacus_cosm011     | * AbacusCosmos Planck LCDM cosmology +10% in sigma8                    | 0.02222 |  0.1199   | 0.6726 | 2.541e-9  | 0.9652 | 0.0     | 3.04   | 0      | 0.0        | -1.0   | 0.0    | 0.905993 |0.905993  |   0.0 |
| abacus_cosm012     | * Euclid Flagship1 LCDM, sigma8_m=0.8279                               | 0.02200 |  0.1212   | 0.6700 | 2.1000e-9 | 0.9600 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.827899 |0.827899  |   0.0 |
| abacus_cosm013     | Euclid Flagship2 LCDM, sigma8_m=0.813715, sigma8_cb=0.817135         | 0.02200 |  0.1206   | 0.6700 | 2.1000e-9 | 0.9600 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.813715 | 0.817135  |   0.0 |
| abacus_cosm014     | * OuterRim LCDM, sigma8=0.80                                           | 0.02258 |  0.1109   | 0.7100 | 2.1591e-9 | 0.9630 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.800000 |0.800000  |   0.0 |
| abacus_cosm015     | * DarkSky LCDM, sigma8=0.835                                           | 0.02215 |  0.1175   | 0.6880 | 2.1852e-9 | 0.9688 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.835005 |0.835005  |   0.0 |
| abacus_cosm016     | * Horizon Run 4 LCDM, sigma8=0.7937                                    | 0.02281 |  0.1120   | 0.7200 | 2.0996e-9 | 0.9600 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.793693 |0.793693  |   0.0 |
| abacus_cosm017     | * IllustrisTNG LCDM, sigma8=0.8159                                     | 0.02230 |  0.1194   | 0.6774 | 2.0671e-9 | 0.9667 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.815903 |0.815903  |   0.0 |
| abacus_cosm018     | * MultiDark Planck LCDM, sigma8=0.8228                                 | 0.02214 |  0.1189   | 0.6777 | 2.1022e-9 | 0.9600 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.819708 |0.819708  |  0.0 |
| abacus_cosm019     | Baseline LCDM with two 0.06 eV neutrinos                             | 0.02237 |  0.1200   | 0.6683 | 2.1353e-09| 0.9649 | 0.0     | 1.0196 | 2      | 0.00064420,0.00064420 | -1.0   | 0.0    |0.805050 | 0.811826  |   0.0 |
| abacus_cosm020     | Baseline LCDM w/ massless neutrinos matching theta_star & sigma8_cb  | 0.02237 |  0.1200   | 0.6790 | 2.0342e-09| 0.9649 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    | 0.811350 |0.811350  |  0.0 |
| abacus_cosm021     | * MassiveNUs massless base                                             | 0.02254 |  0.12446  | 0.700  | 2.1000e-9 | 0.9700 | 0.0     | 3.046  | 0      | 0.0        | -1.0   | 0.0    |0.849842 |0.849842  |   0.0 |
| abacus_cosm022     | * MassiveNUs with one 0.1 eV massive neutrino species                  | 0.02254 |  0.12339  | 0.700  | 2.1000e-9 | 0.9700 | 0.0     | 2.0328 | 1      | 0.001074   | -1.0   | 0.0    |0.824961 | 0.830296  |   0.0 |
| abacus_cosm100     | Baseline +2% ln(omega_b)                                             | 0.02282 |  0.1200   | 0.6777 | 2.0934e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808181 | 0.811575  |   0.0 |
| abacus_cosm101     | Baseline -2% ln(omega_b)                                             | 0.02193 |  0.1200   | 0.6696 | 2.0751e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808156 | 0.811570  |   0.0 |
| abacus_cosm102     | Baseline +3.3% ln(omega_c)                                           | 0.02237 |  0.1240   | 0.6597 | 2.0205e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808270 | 0.811574  |   0.0 |
| abacus_cosm103     | Baseline -3.3% ln(omega_c)                                           | 0.02237 |  0.1161   | 0.6877 | 2.1541e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808075 | 0.811582  |   0.0 |
| abacus_cosm104     | Baseline +0.01 n_s                                                   | 0.02237 |  0.1200   | 0.6736 | 2.0684e-09| 0.9749 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808166 | 0.811572  |   0.0 |
| abacus_cosm105     | Baseline -0.01 n_s                                                   | 0.02237 |  0.1200   | 0.6736 | 2.0999e-09| 0.9549 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808177 | 0.811580  |   0.0 |
| abacus_cosm106     | Baseline +0.02 nrun                                                  | 0.02237 |  0.1200   | 0.6736 | 2.0638e-09| 0.9649 | 0.02    | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808181 | 0.811586  |   0.0 |
| abacus_cosm107     | Baseline -0.02 nrun                                                  | 0.02237 |  0.1200   | 0.6736 | 2.1045e-09| 0.9649 | -0.02   | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808168 | 0.811571  |   0.0 |
| abacus_cosm108     | Baseline +0.1 w0                                                     | 0.02237 |  0.1200   | 0.6444 | 2.2390e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -0.9   | 0.0    | 0.808177 | 0.811570  |   0.0 |
| abacus_cosm109     | Baseline -0.1 w0                                                     | 0.02237 |  0.1200   | 0.7037 | 1.9465e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.1   | 0.0    | 0.808161 | 0.811576  |   0.0 |
| abacus_cosm110     | Baseline +0.4 wa, -0.1 w0                                            | 0.02237 |  0.1200   | 0.6698 | 2.1219e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.1   | 0.4    | 0.808170 | 0.811572  |   0.0 |
| abacus_cosm111     | Baseline -0.4 wa, +0.1 w0                                            | 0.02237 |  0.1200   | 0.6752 | 2.0639e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -0.9   | -0.4   | 0.808179 | 0.811584  |   0.0 |
| abacus_cosm112     | Baseline +2% sigma8                                                  | 0.02237 |  0.1200   | 0.6736 | 2.1672e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.824120 | 0.827591  |   0.0 |
| abacus_cosm113     | Baseline -2% sigma8                                                  | 0.02237 |  0.1200   | 0.6736 | 2.0021e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.792107 | 0.795443  |   0.0 |
| abacus_cosm114     | Baseline +0.3 nnu, +3.3% ln(omega_c), +0.01 n_s                      | 0.02237 |  0.1240   | 0.6947 | 2.0463e-09| 0.9749 | 0.0     | 2.3328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808245 | 0.811563  |   0.0 |
| abacus_cosm115     | Baseline -0.3 nnu, -3.3% ln(omega_c), -0.01 n_s                      | 0.02237 |  0.1161   | 0.6517 | 2.1211e-09| 0.9549 | 0.0     | 1.7328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808089 | 0.811582  |   0.0 |
| abacus_cosm116     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1200   | 0.6736 | 2.3938e-09| 0.9649 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.866133 | 0.869782  |  0.0 |
| abacus_cosm117     | * Baseline +0.83% ln(omega_c)                                          | 0.02237 |  0.1210   | 0.6701 | 2.0675e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808205 | 0.811584  |   0.0 |
| abacus_cosm118     | * Baseline -0.83% ln(omega_c)                                          | 0.02237 |  0.1190   | 0.6771 | 2.1014e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808152 | 0.811582  |   0.0 |
| abacus_cosm119     | * Baseline +0.003 n_s                                                  | 0.02237 |  0.1200   | 0.6736 | 2.0794e-09| 0.9679 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808168 | 0.811573  |   0.0 |
| abacus_cosm120     | * Baseline -0.003 n_s                                                  | 0.02237 |  0.1200   | 0.6736 | 2.0889e-09| 0.9619 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.808181 | 0.811585  |   0.0 |
| abacus_cosm121     | * Baseline +0.025 w0                                                   | 0.02237 |  0.1200   | 0.6662 | 2.1211e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -0.975   | 0.0    | 0.808169 | 0.811571  |   0.0 |
| abacus_cosm122     | * Baseline -0.025 w0                                                   | 0.02237 |  0.1200   | 0.6810 | 2.0483e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.025   | 0.0    | 0.808170 | 0.811577  |   0.0 |
| abacus_cosm123     | * Baseline +0.1 wa, -0.025 w0                                          | 0.02237 |  0.1200   | 0.6729 | 2.0915e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.025   | 0.1    | 0.808176 | 0.811580  |   0.0 |
| abacus_cosm124     | * Baseline -0.1 wa, +0.025 w0                                          | 0.02237 |  0.1200   | 0.6742 | 2.0778e-09| 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -0.975   | -0.1   | 0.808175 | 0.811580  |   0.0 |
| abacus_cosm125     | * Baseline +0.5% sigma8                                                | 0.02237 |  0.1200   | 0.6736 | 2.1039e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.811995 | 0.815415  |   0.0 |
| abacus_cosm126     | * Baseline -0.5% sigma8                                                | 0.02237 |  0.1200   | 0.6736 | 2.0622e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.803908 | 0.807294  |   0.0 |
| abacus_cosm130     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1200   | 0.6736 | 1.6140e-09| 0.9649 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.711201 | 0.714197  |   0.0 |
| abacus_cosm131     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1086   | 0.7165 | 2.3146e-09| 0.9649 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.807866 | 0.811587  |   0.0 |
| abacus_cosm132     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1200   | 0.6736 | 2.1791e-09| 0.9049 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.808189 | 0.811584  |   0.0 |
| abacus_cosm133     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1200   | 0.6736 | 2.6144e-09| 0.9649 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.905163 | 0.908976  |   0.0 |
| abacus_cosm134     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1326   | 0.6319 | 1.9066e-09| 0.9649 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.808458 | 0.811566  |   0.0 |
| abacus_cosm135     | Emulator grid around baseline cosmology                              | 0.02237 |  0.1200   | 0.6736 | 1.9904e-09| 1.0249 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.808160 | 0.811573  |   0.0 |
| abacus_cosm136     | Emulator grid around baseline cosmology                              | 0.02073 |  0.1192   | 0.6618 | 2.5239e-09| 0.9303 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.882475 | 0.886249  |   0.0 |
| abacus_cosm137     | * Emulator grid around baseline cosmology                              | 0.02212 |  0.1271   | 0.6472 | 1.6540e-09| 0.9252 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.729693 | 0.732609  |   0.0 |
| abacus_cosm138     | * Emulator grid around baseline cosmology                              | 0.02108 |  0.1138   | 0.6847 | 2.2282e-09| 0.9723 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.821432 | 0.825095  |   0.0 |
| abacus_cosm139     | * Emulator grid around baseline cosmology                              | 0.02416 |  0.1128   | 0.7164 | 2.1681e-09| 0.9732 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.793003 | 0.796493  |   0.0 |
| abacus_cosm140     | * Emulator grid around baseline cosmology                              | 0.02096 |  0.1221   | 0.6536 | 1.8126e-09| 0.9893 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.772033 | 0.775267  |   0.0 |
| abacus_cosm141     | * Emulator grid around baseline cosmology                              | 0.02381 |  0.1272   | 0.6623 | 1.9945e-09| 0.9384 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.799575 | 0.802737  |   0.0 |
| abacus_cosm142     | * Emulator grid around baseline cosmology                              | 0.02287 |  0.1130   | 0.7038 | 1.6701e-09| 0.9927 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.707082 | 0.710219  |   0.0 |
| abacus_cosm143     | * Emulator grid around baseline cosmology                              | 0.02206 |  0.1278   | 0.6443 | 2.1084e-09| 0.9952 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.847522 | 0.850903  |   0.0 |
| abacus_cosm144     | * Emulator grid around baseline cosmology                              | 0.02210 |  0.1130   | 0.6968 | 2.7653e-09| 0.9279 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.891360 | 0.895324  |   0.0 |
| abacus_cosm145     | * Emulator grid around baseline cosmology                              | 0.02428 |  0.1186   | 0.6961 | 2.1634e-09| 0.9347 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.801404 | 0.804769  |   0.0 |
| abacus_cosm146     | Emulator grid around baseline cosmology                              | 0.02097 |  0.1180   | 0.6682 | 1.9020e-09| 0.9351 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000  | 0.762696 | 0.765984  |  0.0 |
| abacus_cosm147     | Emulator grid around baseline cosmology                              | 0.02113 |  0.1215   | 0.6498 | 1.9081e-09| 0.9587 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.809 | -0.628  | 0.777157 | 0.780416  |   0.0 |
| abacus_cosm148     | Emulator grid around baseline cosmology                              | 0.02289 |  0.1201   | 0.6199 | 1.9629e-09| 0.9380 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.925 | 0.393  | 0.714913 | 0.717888  |   0.0 |
| abacus_cosm149     | Emulator grid around baseline cosmology                              | 0.02188 |  0.1200   | 0.6688 | 2.1521e-09| 0.9913 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.174 | 0.613  | 0.824854 | 0.828343  |   0.0 |
| abacus_cosm150     | Emulator grid around baseline cosmology                              | 0.02248 |  0.1216   | 0.7224 | 2.5099e-09| 0.9355 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.090 | -0.373  | 0.937655 | 0.941570  |   0.0 |
| abacus_cosm151     | Emulator grid around baseline cosmology                              | 0.02315 |  0.1254   | 0.6582 | 2.2686e-09| 0.9757 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.826 | -0.615  | 0.860820 | 0.864288  |   0.0 |
| abacus_cosm152     | Emulator grid around baseline cosmology                              | 0.02165 |  0.1148   | 0.6204 | 1.7965e-09| 0.9541 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.732 | -0.187  | 0.677885 | 0.680849  |   0.0 |
| abacus_cosm153     | Emulator grid around baseline cosmology                              | 0.02192 |  0.1199   | 0.6092 | 2.2946e-09| 0.9917 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.735 | -0.172  | 0.794389 | 0.797729  |   0.0 |
| abacus_cosm154     | Emulator grid around baseline cosmology                              | 0.02158 |  0.1148   | 0.7426 | 2.0689e-09| 0.9538 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.076 | -0.395  | 0.838698 | 0.842413  |   0.0 |
| abacus_cosm155     | Emulator grid around baseline cosmology                              | 0.02369 |  0.1184   | 0.6247 | 2.0723e-09| 0.9713 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.727 | -0.184  | 0.735302 | 0.738388  |   0.0 |
| abacus_cosm156     | Emulator grid around baseline cosmology                              | 0.02202 |  0.1261   | 0.6499 | 1.9738e-09| 0.9678 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.176 | 0.621  | 0.801974 | 0.805210  |   0.0 |
| abacus_cosm157     | Emulator grid around baseline cosmology                              | 0.02247 |  0.1214   | 0.6668 | 2.5108e-09| 0.9356 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.167 | 0.616  | 0.872315 | 0.875941  |   0.0 |
| abacus_cosm158     | Emulator grid around baseline cosmology                              | 0.02201 |  0.1262   | 0.6958 | 1.8626e-09| 0.9667 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.082 | -0.392  | 0.829816 | 0.833179  |   0.0 |
| abacus_cosm159     | Emulator grid around baseline cosmology                              | 0.02206 |  0.1261   | 0.5967 | 1.7977e-09| 0.9673 | 0.000  | 2.0328 | 1      | 0.00064420 | -0.726 | -0.220  | 0.718521 | 0.721402  |   0.0 |
| abacus_cosm160     | Emulator grid around baseline cosmology                              | 0.02223 |  0.1185   | 0.7456 | 2.0963e-09| 0.9942 | 0.000  | 2.0328 | 1      | 0.00064420 | -1.271 | 0.217  | 0.876756 | 0.880523  |   0.0 |
| abacus_cosm161     | * Emulator grid around baseline cosmology                              | 0.02282 |  0.1274   | 0.7330 | 1.9688e-09| 0.9649 | 0.026  | 2.7283 | 1      | 0.00064420 | -1.000 | 0.000  | 0.793066 | 0.796247  |   0.0 |
| abacus_cosm162     | * Emulator grid around baseline cosmology                              | 0.02136 |  0.1048   | 0.6383 | 2.1592e-09| 0.9297 | -0.026  | 1.3521 | 1      | 0.00064420 | -1.000 | 0.000  | 0.779589 | 0.783285  |   0.0 |
| abacus_cosm163     | * Emulator grid around baseline cosmology                              | 0.02135 |  0.1290   | 0.7280 | 2.1689e-09| 0.9922 | -0.018  | 2.8575 | 1      | 0.00064420 | -1.000 | 0.000  | 0.838824 | 0.842187  |   0.0 |
| abacus_cosm164     | * Emulator grid around baseline cosmology                              | 0.02173 |  0.1091   | 0.6042 | 2.0003e-09| 0.9211 | 0.016  | 1.1769 | 1      | 0.00064420 | -1.000 | 0.000  | 0.774159 | 0.777681  |   0.0 |
| abacus_cosm165     | * Emulator grid around baseline cosmology                              | 0.02225 |  0.1278   | 0.7293 | 2.0676e-09| 1.0241 | 0.026  | 2.7558 | 1      | 0.00064420 | -1.000 | 0.000  | 0.835954 | 0.839319  |   0.0 |
| abacus_cosm166     | * Emulator grid around baseline cosmology                              | 0.02306 |  0.1151   | 0.6826 | 2.2779e-09| 0.9691 | 0.038  | 1.9089 | 1      | 0.00064420 | -1.000 | 0.000  | 0.837463 | 0.841106  |   0.0 |
| abacus_cosm167     | * Emulator grid around baseline cosmology                              | 0.02248 |  0.1400   | 0.7050 | 1.7321e-09| 0.9715 | -0.017  | 2.8889 | 1      | 0.00064420 | -1.000 | 0.000  | 0.768419 | 0.771255  |   0.0 |
| abacus_cosm168     | * Emulator grid around baseline cosmology                              | 0.02157 |  0.1084   | 0.6070 | 2.5378e-09| 0.9275 | 0.016  | 1.1911 | 1      | 0.00064420 | -1.000 | 0.000  | 0.871407 | 0.875401  |   0.0 |
| abacus_cosm169     | * Emulator grid around baseline cosmology                              | 0.02189 |  0.1222   | 0.6474 | 1.8067e-09| 0.9898 | 0.038  | 1.9109 | 1      | 0.00064420 | -1.000 | 0.000  | 0.777925 | 0.781158  |   0.0 |
| abacus_cosm170     | * Emulator grid around baseline cosmology                              | 0.02319 |  0.1076   | 0.6418 | 1.7994e-09| 0.9387 | -0.026  | 1.3411 | 1      | 0.00064420 | -1.000 | 0.000  | 0.716059 | 0.719332  |   0.0 |
| abacus_cosm171     | * Emulator grid around baseline cosmology                              | 0.02348 |  0.1272   | 0.6733 | 2.2585e-09| 0.9762 | -0.038  | 2.1543 | 1      | 0.00064420 | -1.000 | 0.000  | 0.852878 | 0.856267  |   0.0 |
| abacus_cosm172     | * Emulator grid around baseline cosmology                              | 0.02282 |  0.1032   | 0.6369 | 2.1259e-09| 0.9012 | 0.017  | 1.1954 | 1      | 0.00064420 | -1.000 | 0.000  | 0.765650 | 0.769278  |   0.0 |
| abacus_cosm173     | * Emulator grid around baseline cosmology                              | 0.02322 |  0.1161   | 0.6800 | 1.8904e-09| 0.9628 | 0.038  | 1.9049 | 1      | 0.00064420 | -1.000 | 0.000  | 0.763962 | 0.767255  |   0.0 |
| abacus_cosm174     | * Emulator grid around baseline cosmology                              | 0.02302 |  0.1064   | 0.6427 | 2.4889e-09| 0.9437 | -0.026  | 1.3242 | 1      | 0.00064420 | -1.000 | 0.000  | 0.840113 | 0.843996  |   0.0 |
| abacus_cosm175     | Emulator grid around baseline cosmology                              | 0.02173 |  0.1336   | 0.6432 | 1.7429e-09| 0.9898 | -0.003  | 2.7456 | 1      | 0.00064420 | -0.911 | 0.350  | 0.708760 | 0.711484 |   0.0 |
| abacus_cosm176     | * Emulator grid around baseline cosmology                              | 0.02238 |  0.1199   | 0.6972 | 2.3120e-09| 0.9459 | 0.036  | 1.9043 | 1      | 0.00064420 | -1.222 | 0.339  | 0.892483 | 0.896318  |   0.0 |
| abacus_cosm177     | * Emulator grid around baseline cosmology                              | 0.02239 |  0.1344   | 0.6820 | 2.0641e-09| 1.0002 | 0.007  | 2.8643 | 1      | 0.00064420 | -0.757 | -0.443  | 0.806026 | 0.809110  |   0.0 |
| abacus_cosm178     | * Emulator grid around baseline cosmology                              | 0.02234 |  0.1204   | 0.6542 | 1.9665e-09| 0.9424 | 0.037  | 1.8987 | 1      | 0.00064420 | -0.874 | -0.455  | 0.791239 | 0.794555  |   0.0 |
| abacus_cosm179     | * Emulator grid around baseline cosmology                              | 0.02240 |  0.1067   | 0.5881 | 2.2365e-09| 0.9308 | -0.003  | 1.1884 | 1      | 0.00064420 | -0.755 | -0.435  | 0.775969 | 0.779541  |   0.0 |
| abacus_cosm180     | * Emulator grid around baseline cosmology                              | 0.02258 |  0.1209   | 0.7451 | 2.2790e-09| 0.9796 | -0.034  | 2.1722 | 1      | 0.00064420 | -1.108 | -0.274  | 0.894071 | 0.897833  |   0.0 |
| abacus_cosm181     | * Emulator grid around baseline cosmology                              | 0.02169 |  0.1112   | 0.5745 | 2.0651e-09| 0.9336 | -0.013  | 1.4059 | 1      | 0.00064420 | -0.910 | 0.350  | 0.730036 | 0.733292  |   0.0 |
| abacus_cosm200     | DESI DR2+CMB w0wa best-fit                                           | 0.02242 |  0.1198   | 0.6723|  2.1143e-09| 0.9713 | 0.000   | 2.0328 | 1      | 0.00064420 | -0.824 | -0.641 | 0.816477 | 0.819921  |   0.0 |
| abacus_cosm201     | DESI DR2+CMB LCDM high-tau                                           | 0.02251 |  0.1178   | 0.6827| 2.2258e-09| 0.9761 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.830463 | 0.834018  |   0.0 |
| abacus_cosm202 | FLAMINGO Planck (FLAMINGO-matched 2026-11-17: 1 x 0.06 eV, flamingo_prod.pre) | 0.0223834611 | 0.1201106763 | 0.6732 | 2.1010e-09 | 0.966 | 0.000 | 2.0308 | 1 | 0.000644201361 | -1 | 0.0 | 0.811828 | 0.815305 |  0.0 |
| abacus_cosm203 | FLAMINGO PlanckNu0p12Var (FLAMINGO-matched 2026-11-17: 3 x 0.04 eV degenerate, flamingo_prod.pre) | 0.0224316786 | 0.1190969634 | 0.6727 | 2.1130e-09 | 0.967 | 0.000 | 0.00441 | 1 | 0.001288402722 | -1 | 0.0 | 0.798967 | 0.806030 |  0.0 |
| abacus_cosm204 | FLAMINGO PlanckNu0p24Fix (FLAMINGO-matched 2026-11-17: 3 x 0.08 eV degenerate, flamingo_prod.pre) | 0.0223834611 | 0.1181777859 | 0.6732 | 2.1010e-09 | 0.966 | 0.000 | 0.00441 | 1 | 0.002576805444 | -1 | 0.0 | 0.767681 | 0.780642 |  0.0 |
| abacus_cosm205 | FLAMINGO PlanckNu0p48Fix (FLAMINGO-matched 2026-11-17: 3 x 0.16 eV degenerate, flamingo_prod.pre) | 0.0223834611 | 0.1156013539 | 0.6732 | 2.1010e-09 | 0.966 | 0.000 | 0.00441 | 1 | 0.005153610888 | -1 | 0.0 | 0.708640 | 0.730190 |  0.0 |
| abacus_cosm206 | FLAMINGO PlanckNu0p24Var (FLAMINGO-matched 2026-11-17: 3 x 0.08 eV degenerate, flamingo_prod.pre) | 0.0223750922 | 0.1190542644 | 0.6623 | 2.1090e-09 | 0.968 | 0.000 | 0.00441 | 1 | 0.002576805444 | -1 | 0.0 | 0.770647 | 0.783557 |  0.0 |
| abacus_cosm207 | FLAMINGO D3A, fiducial (FLAMINGO-matched 2026-11-17: 1 x 0.06 eV, flamingo_prod.pre) | 0.0225387846 | 0.1187279174 | 0.681 | 2.0990e-09 | 0.967 | 0.000 | 2.0308 | 1 | 0.000644201361 | -1 | 0.0 | 0.806879 | 0.810369 |  0.0 |
| abacus_cosm208 | FLAMINGO LS8, low-S8 lensing cosmology (FLAMINGO-matched 2026-11-17: 1 x 0.06 eV, flamingo_prod.pre) | 0.0220003652 | 0.1192182534 | 0.682 | 1.8360e-09 | 0.965 | 0.000 | 2.0308 | 1 | 0.000644201361 | -1 | 0.0 | 0.759599 | 0.762885 |  0.0 |
| abacus_cosm209     | c000 no-wiggle (acoustic peak removed in xi) | 0.02237 |  0.1200   | 0.6736 | 2.0830e-9 | 0.9649 | 0.0     | 2.0328 | 1      | 0.00064420 | -1.0   | 0.0    | 0.807952 | 0.811355  |   0.0 |
| abacus_cosm210     | DESI DR2+CMB LCDM                                                    | 0.02247 |  0.1186   | 0.6795| 2.1394e-09| 0.9740 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.816482 | 0.819957  |   0.0 |
| abacus_cosm211 | 0.12 eV single species; theta_s matched, sigma8_cb = 0.811355 | 0.02237 | 0.1200 | 0.6680 | 2.1442e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.0012884 | -1.000 | 0.000 | 0.805187 | 0.811356 |  0.0 |
| abacus_cosm212 | 0.24 eV single species; theta_s matched, sigma8_cb = 0.811355 | 0.02237 | 0.1200 | 0.6573 | 2.2738e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.0025768 | -1.000 | 0.000 | 0.801151 | 0.811361 |  0.0 |
| abacus_cosm213 | massless neutrino; theta_s matched, sigma8_cb = 0.753159 | 0.02237 | 0.1200 | 0.6790 | 1.7528e-09 | 0.9649 | 0.000 | 3.046 | 0 | 0.0 | -1.000 | 0.000 | 0.753144 | 0.753144 |  0.0 |
| abacus_cosm214 | 0.12 eV single species; theta_s matched, sigma8_cb = 0.753159 | 0.02237 | 0.1200 | 0.6680 | 1.8476e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.0012884 | -1.000 | 0.000 | 0.747426 | 0.753152 |  0.0 |
| abacus_cosm215 | 0.24 eV single species; theta_s matched, sigma8_cb = 0.753159 | 0.02237 | 0.1200 | 0.6573 | 1.9593e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.0025768 | -1.000 | 0.000 | 0.743684 | 0.753162 |  0.0 |
| abacus_cosm216 | massless neutrino; theta_s matched, sigma8_cb = 0.869782 | 0.02237 | 0.1200 | 0.6790 | 2.3377e-09 | 0.9649 | 0.000 | 3.046 | 0 | 0.0 | -1.000 | 0.000 | 0.869773 | 0.869773 |  0.0 |
| abacus_cosm217 | 0.12 eV single species; theta_s matched, sigma8_cb = 0.869782 | 0.02237 | 0.1200 | 0.6680 | 2.4641e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.0012884 | -1.000 | 0.000 | 0.863164 | 0.869777 |  0.0 |
| abacus_cosm218 | 0.24 eV single species; theta_s matched, sigma8_cb = 0.869782 | 0.02237 | 0.1200 | 0.6573 | 2.6130e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.0025768 | -1.000 | 0.000 | 0.858831 | 0.869777 |  0.0 |
| abacus_cosm220     | core4.5d; theta_s factor=1.0100                                    | 0.02237 |  0.1200   | 0.7088| 2.0374e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.808155 | 0.811573  |   0.0 |
| abacus_cosm221     | core4.5d; theta_s factor=0.9900                                    | 0.02237 |  0.1200   | 0.6391| 2.1375e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.808184 | 0.811575  |   0.0 |
| abacus_cosm222     | core4.5d; theta_s factor=1.0200                                    | 0.02237 |  0.1200   | 0.7447| 1.9965e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.808153 | 0.811582  |   0.0 |
| abacus_cosm223     | core4.5d; theta_s factor=0.9800                                    | 0.02237 |  0.1200   | 0.6054| 2.1984e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.808199 | 0.811574  |   0.0 |
| abacus_cosm224     | core4.5d; theta_s factor=1.0000                                    | 0.02472 |  0.1200   | 0.6952| 2.1331e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.808223 | 0.811576  |   0.0 |
| abacus_cosm225     | core4.5d; theta_s factor=1.0000                                    | 0.02024 |  0.1200   | 0.6546| 2.0407e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.808131 | 0.811583  |   0.0 |
| abacus_cosm230     | core4.5d; theta_s factor=1.0000                                    | 0.02237 |  0.1288   | 0.6439| 2.2989e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.876974 | 0.880437  |   0.0 |
| abacus_cosm231     | core4.5d; theta_s factor=1.0000                                    | 0.02237 |  0.1118   | 0.7039| 1.8773e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.739400 | 0.742719  |   0.0 |
| abacus_cosm232     | core4.5d; theta_s factor=1.0000                                    | 0.02237 |  0.1118   | 0.7039| 2.6381e-09| 0.9649 | 0.000   | 2.0328 | 1      | 0.00064420 | -1.000 | 0.000 | 0.876513 | 0.880447  |   0.0 |
| abacus_cosm233 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1288 | 0.6439 | 1.6359e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.739784 | 0.742706 |  0.0 |
| abacus_cosm234 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6736 | 2.3747e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.876737 | 0.880437 |  0.0 |
| abacus_cosm235 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6736 | 1.8015e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.739594 | 0.742703 |  0.0 |
| abacus_cosm236 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6736 | 2.5317e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.876763 | 0.880449 |  0.0 |
| abacus_cosm237 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6736 | 1.6899e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.739598 | 0.742719 |  0.0 |
| abacus_cosm238 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1200 | 0.7234 | 2.3774e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.876734 | 0.880447 |  0.0 |
| abacus_cosm239 | core4.5d; theta_s factor=0.9859 | 0.02237 | 0.1200 | 0.6252 | 1.8102e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.739609 | 0.742706 |  0.0 |
| abacus_cosm240 | core4.5d; theta_s factor=0.9859 | 0.02237 | 0.1200 | 0.6252 | 2.5439e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.876777 | 0.880448 |  0.0 |
| abacus_cosm241 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1200 | 0.7234 | 1.6918e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.739590 | 0.742722 |  0.0 |
| abacus_cosm242 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1288 | 0.6439 | 1.8926e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808372 | 0.811570 |  0.0 |
| abacus_cosm243 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1118 | 0.7039 | 2.3152e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.807958 | 0.811578 |  0.0 |
| abacus_cosm244 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1288 | 0.6439 | 2.0146e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808389 | 0.811574 |  0.0 |
| abacus_cosm245 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1118 | 0.7039 | 2.1686e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.807953 | 0.811586 |  0.0 |
| abacus_cosm246 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1288 | 0.6930 | 1.8819e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808370 | 0.811581 |  0.0 |
| abacus_cosm247 | core4.5d; theta_s factor=0.9859 | 0.02237 | 0.1118 | 0.6548 | 2.3106e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.807975 | 0.811582 |  0.0 |
| abacus_cosm248 | core4.5d; theta_s factor=0.9859 | 0.02237 | 0.1288 | 0.5962 | 2.0396e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808406 | 0.811577 |  0.0 |
| abacus_cosm249 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1118 | 0.7545 | 2.1844e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.807939 | 0.811583 |  0.0 |
| abacus_cosm250 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1200 | 0.7234 | 1.9511e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808152 | 0.811580 |  0.0 |
| abacus_cosm251 | core4.5d; theta_s factor=0.9859 | 0.02237 | 0.1200 | 0.6252 | 2.2255e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808204 | 0.811581 |  0.0 |
| abacus_cosm252 | core4.5d; theta_s factor=0.9859 | 0.02237 | 0.1200 | 0.6252 | 2.0978e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808182 | 0.811573 |  0.0 |
| abacus_cosm253 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1200 | 0.7234 | 2.0898e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808157 | 0.811573 |  0.0 |
| abacus_cosm254 | core4.5d; theta_s factor=1.0000 | 0.02401 | 0.1200 | 0.6886 | 1.7740e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.739634 | 0.742717 |  0.0 |
| abacus_cosm255 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6736 | 2.4528e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.876742 | 0.880435 |  0.0 |
| abacus_cosm256 | core4.5d; theta_s factor=1.0000 | 0.02401 | 0.1288 | 0.6590 | 1.9792e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808409 | 0.811570 |  0.0 |
| abacus_cosm257 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1118 | 0.7039 | 2.2416e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.807963 | 0.811590 |  0.0 |
| abacus_cosm258 | core4.5d; theta_s factor=1.0000 | 0.02401 | 0.1200 | 0.6886 | 2.0494e-09 | 1.0073 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808204 | 0.811579 |  0.0 |
| abacus_cosm259 | core4.5d; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6736 | 2.1511e-09 | 0.9225 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808177 | 0.811575 |  0.0 |
| abacus_cosm260 | core4.5d; theta_s factor=0.9859 | 0.02401 | 0.1200 | 0.6395 | 2.1935e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808223 | 0.811572 |  0.0 |
| abacus_cosm261 | core4.5d; theta_s factor=1.0141 | 0.02237 | 0.1200 | 0.7234 | 2.0200e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000 | 0.808151 | 0.811573 |  0.0 |
| abacus_cosm262 | 0.12 eV as 3 x 0.04 eV degenerate (N_ncdm 1 x deg_ncdm 3; cf. c211); theta_s matched, sigma8_cb = 0.811355 | 0.02237 | 0.1200 | 0.6686 | 2.1249e-09 | 0.9649 | 0.000 | 0.00641 | 1 | 0.0012884 | -1.000 | 0.000 | 0.804376 | 0.811353 |  0.0 |
| abacus_cosm263 | 0.24 eV as 3 x 0.08 eV degenerate (N_ncdm 1 x deg_ncdm 3; cf. c212); theta_s matched, sigma8_cb = 0.811355 | 0.02237 | 0.1200 | 0.6573 | 2.2470e-09 | 0.9649 | 0.000 | 0.00641 | 1 | 0.0025768 | -1.000 | 0.000 | 0.798373 | 0.811359 |  0.0 |
| abacus_cosm264 | 0.12 eV as 3 x 0.04 eV degenerate (N_ncdm 1 x deg_ncdm 3; cf. c214); theta_s matched, sigma8_cb = 0.753159 | 0.02237 | 0.1200 | 0.6686 | 1.8310e-09 | 0.9649 | 0.000 | 0.00641 | 1 | 0.0012884 | -1.000 | 0.000 | 0.746679 | 0.753156 |  0.0 |
| abacus_cosm265 | 0.24 eV as 3 x 0.08 eV degenerate (N_ncdm 1 x deg_ncdm 3; cf. c215); theta_s matched, sigma8_cb = 0.753159 | 0.02237 | 0.1200 | 0.6573 | 1.9362e-09 | 0.9649 | 0.000 | 0.00641 | 1 | 0.0025768 | -1.000 | 0.000 | 0.741104 | 0.753159 |  0.0 |
| abacus_cosm266 | 0.12 eV as 3 x 0.04 eV degenerate (N_ncdm 1 x deg_ncdm 3; cf. c217); theta_s matched, sigma8_cb = 0.869782 | 0.02237 | 0.1200 | 0.6686 | 2.4420e-09 | 0.9649 | 0.000 | 0.00641 | 1 | 0.0012884 | -1.000 | 0.000 | 0.862308 | 0.869788 |  0.0 |
| abacus_cosm267 | 0.24 eV as 3 x 0.08 eV degenerate (N_ncdm 1 x deg_ncdm 3; cf. c218); theta_s matched, sigma8_cb = 0.869782 | 0.02237 | 0.1200 | 0.6573 | 2.5822e-09 | 0.9649 | 0.000 | 0.00641 | 1 | 0.0025768 | -1.000 | 0.000 | 0.855853 | 0.869774 |  0.0 |
| abacus_cosm270 | dark energy w0=-0.900 wa=0.400; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6080 | 2.5117e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.900 | 0.400 | 0.807985 | 0.811362 |  0.0 |
| abacus_cosm271 | dark energy w0=-1.100 wa=0.400; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6698 | 2.1208e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.100 | 0.400 | 0.807960 | 0.811362 |  0.0 |
| abacus_cosm272 | dark energy w0=-1.300 wa=0.400; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7340 | 1.8343e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.300 | 0.400 | 0.807931 | 0.811353 |  0.0 |
| abacus_cosm273 | dark energy w0=-0.700 wa=0.000; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.5884 | 2.6178e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.700 | 0.000 | 0.807981 | 0.811350 |  0.0 |
| abacus_cosm274 | dark energy w0=-1.300 wa=0.000; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7664 | 1.7113e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.300 | 0.000 | 0.807919 | 0.811351 |  0.0 |
| abacus_cosm275 | dark energy w0=-0.700 wa=-0.400; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6204 | 2.3621e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.700 | -0.400 | 0.807963 | 0.811347 |  0.0 |
| abacus_cosm276 | dark energy w0=-0.900 wa=-0.400; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6752 | 2.0627e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.900 | -0.400 | 0.807944 | 0.811348 |  0.0 |
| abacus_cosm277 | dark energy w0=-1.100 wa=-0.400; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7337 | 1.8183e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.100 | -0.400 | 0.807933 | 0.811356 |  0.0 |
| abacus_cosm278 | dark energy w0=-0.640 wa=-0.640; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6221 | 2.3418e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.640 | -0.640 | 0.807968 | 0.811353 |  0.0 |
| abacus_cosm279 | dark energy w0=-0.840 wa=-0.640; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6754 | 2.0557e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.840 | -0.640 | 0.807947 | 0.811352 |  0.0 |
| abacus_cosm280 | dark energy w0=-1.040 wa=-0.640; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7326 | 1.8185e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.040 | -0.640 | 0.807926 | 0.811349 |  0.0 |
| abacus_cosm281 | dark energy w0=-0.575 wa=-0.900; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6232 | 2.3259e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.575 | -0.900 | 0.807962 | 0.811347 |  0.0 |
| abacus_cosm282 | dark energy w0=-0.775 wa=-0.900; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6752 | 2.0511e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.775 | -0.900 | 0.807949 | 0.811353 |  0.0 |
| abacus_cosm283 | dark energy w0=-0.975 wa=-0.900; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7310 | 1.8206e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.975 | -0.900 | 0.807942 | 0.811364 |  0.0 |
| abacus_cosm284 | dark energy w0=-0.475 wa=-1.300; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6239 | 2.3103e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.475 | -1.300 | 0.807978 | 0.811364 |  0.0 |
| abacus_cosm285 | dark energy w0=-0.675 wa=-1.300; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6741 | 2.0488e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.675 | -1.300 | 0.807945 | 0.811350 |  0.0 |
| abacus_cosm286 | dark energy w0=-0.875 wa=-1.300; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7281 | 1.8262e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.875 | -1.300 | 0.807927 | 0.811349 |  0.0 |
| abacus_cosm287 | dark energy w0=-0.300 wa=-2.000; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6231 | 2.2996e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.300 | -2.000 | 0.807966 | 0.811352 |  0.0 |
| abacus_cosm288 | dark energy w0=-0.500 wa=-2.000; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6704 | 2.0550e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.500 | -2.000 | 0.807955 | 0.811359 |  0.0 |
| abacus_cosm289 | dark energy w0=-0.700 wa=-2.000; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.7218 | 1.8422e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.700 | -2.000 | 0.807945 | 0.811366 |  0.0 |
| abacus_cosm290 | dark energy w0=-0.250 wa=-3.000; theta_s factor=1.0000 | 0.02237 | 0.1200 | 0.6630 | 2.0777e-09 | 0.9649 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.250 | -3.000 | 0.807948 | 0.811350 |  0.0 |
| abacus_cosm291 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0000 | 0.02242 | 0.1198 | 0.6723 | 2.1985e-09 | 0.9713 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.832576 | 0.836088 |  0.0 |
| abacus_cosm292 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0000 | 0.02242 | 0.1198 | 0.6723 | 2.0295e-09 | 0.9713 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.799935 | 0.803310 |  0.0 |
| abacus_cosm293 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0000 | 0.02242 | 0.1238 | 0.6581 | 2.0517e-09 | 0.9713 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.816363 | 0.819706 |  0.0 |
| abacus_cosm294 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0000 | 0.02242 | 0.1159 | 0.6868 | 2.1805e-09 | 0.9713 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.816149 | 0.819696 |  0.0 |
| abacus_cosm295 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0000 | 0.02242 | 0.1198 | 0.6723 | 2.0972e-09 | 0.9813 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.816252 | 0.819697 |  0.0 |
| abacus_cosm296 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0000 | 0.02242 | 0.1198 | 0.6723 | 2.1291e-09 | 0.9613 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.816251 | 0.819692 |  0.0 |
| abacus_cosm297 | dark energy w0=-0.824 wa=-0.641; theta_s factor=1.0200 | 0.02242 | 0.1198 | 0.7449 | 2.0125e-09 | 0.9713 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.816225 | 0.819694 |  0.0 |
| abacus_cosm298 | dark energy w0=-0.824 wa=-0.641; theta_s factor=0.9800 | 0.02242 | 0.1198 | 0.6034 | 2.2395e-09 | 0.9713 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.824 | -0.641 | 0.816277 | 0.819690 |  0.0 |
| abacus_cosm300 | Baseline LCDM with two 0.06 eV neutrinos                             | 0.02237 |  0.1200   | 0.6683 | 2.1353e-09| 0.9649 | 0.0     | 1.0196 | 2      | 0.00064420,0.00064420 | -1.0   | 0.0    | 0.748696 | 0.754906 |   0.0 |
| abacus_cosm301 | Baseline LCDM with two 0.06 eV neutrinos                             | 0.02237 |  0.1200   | 0.6683 | 2.1353e-09| 0.9649 | 0.0     | 1.0196 | 2      | 0.00064420,0.00064420 | -1.0   | 0.0    | 0.861404 | 0.868548 |   0.0 |
| abacus_cosm302 | FLAMINGO Planck parameters as c202, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0223834611 | 0.1201106763 | 0.6732 | 2.1010e-09 | 0.966 | 0.000 | 2.0308 | 1 | 0.000644201361 | -1 | 0.0 | 0.812173 | 0.815591 |  0.0 |
| abacus_cosm303 | FLAMINGO PlanckNu0p12Var parameters as c203, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0224316786 | 0.1190969634 | 0.6727 | 2.1130e-09 | 0.967 | 0.000 | 0.00441 | 1 | 0.001288402722 | -1 | 0.0 | 0.799716 | 0.806697 |  0.0 |
| abacus_cosm304 | FLAMINGO PlanckNu0p24Fix parameters as c204, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0223834611 | 0.1181777859 | 0.6732 | 2.1010e-09 | 0.966 | 0.000 | 0.00441 | 1 | 0.002576805444 | -1 | 0.0 | 0.768796 | 0.781500 |  0.0 |
| abacus_cosm305 | FLAMINGO PlanckNu0p48Fix parameters as c205, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0223834611 | 0.1156013539 | 0.6732 | 2.1010e-09 | 0.966 | 0.000 | 0.00441 | 1 | 0.005153610888 | -1 | 0.0 | 0.710613 | 0.731663 |  0.0 |
| abacus_cosm306 | FLAMINGO PlanckNu0p24Var parameters as c206, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0223750922 | 0.1190542644 | 0.6623 | 2.1090e-09 | 0.968 | 0.000 | 0.00441 | 1 | 0.002576805444 | -1 | 0.0 | 0.771766 | 0.784419 |  0.0 |
| abacus_cosm307 | FLAMINGO D3A parameters as c207, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0225387846 | 0.1187279174 | 0.681 | 2.0990e-09 | 0.967 | 0.000 | 2.0308 | 1 | 0.000644201361 | -1 | 0.0 | 0.807223 | 0.810653 |  0.0 |
| abacus_cosm308 | FLAMINGO LS8 parameters as c208, AbacusAurora CLASS settings (abacus_base.pre: HyRec, pk_ref precision, YHe BBN, reio_camb) | 0.0220003652 | 0.1192182534 | 0.682 | 1.8360e-09 | 0.965 | 0.000 | 2.0308 | 1 | 0.000644201361 | -1 | 0.0 | 0.759922 | 0.763153 |  0.0 |
| abacus_cosm310 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.775110 | 0.778400 |  -0.4 |
| abacus_cosm311 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.794964 | 0.798338 |  -0.2 |
| abacus_cosm312 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.805012 | 0.808429 |  -0.1 |
| abacus_cosm313 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.815149 | 0.818609 |  0.0 |
| abacus_cosm314 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.825356 | 0.828859 |   0.1 |
| abacus_cosm315 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.835653 | 0.839200 |   0.2 |
| abacus_cosm316 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.856495 | 0.860131 |   0.4 |
| abacus_cosm317 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.720852 | 0.723912 |  -0.4 |
| abacus_cosm318 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.739316 | 0.742454 |  -0.2 |
| abacus_cosm319 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.748661 | 0.751839 |  -0.1 |
| abacus_cosm320 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.758089 | 0.761306 |     0 |
| abacus_cosm321 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.767581 | 0.770839 |   0.1 |
| abacus_cosm322 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.777157 | 0.780456 |   0.2 |
| abacus_cosm323 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.796541 | 0.799922 |   0.4 |
| abacus_cosm324 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.829368 | 0.832888 |  -0.4 |
| abacus_cosm325 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.850611 | 0.854222 |  -0.2 |
| abacus_cosm326 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.861363 | 0.865019 |  -0.1 |
| abacus_cosm327 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.872209 | 0.875912 |     0 |
| abacus_cosm328 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.883131 | 0.886879 |   0.1 |
| abacus_cosm329 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.894149 | 0.897944 |   0.2 |
| abacus_cosm330 | LCDM modified gravity progression | 0.02241 | 0.1196 | 0.6746 | 2.1201e-09 | 0.9709 | 0.000 | 2.0328 | 1 | 0.00064420 | -1.000 | 0.000  | 0.916450 | 0.920340 |   0.4 |
| abacus_cosm331 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.781506 | 0.784826 |  -0.4 |
| abacus_cosm332 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.799416 | 0.802812 |  -0.2 |
| abacus_cosm333 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.808505 | 0.811940 |  -0.1 |
| abacus_cosm334 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.817314 | 0.820786 |  0.0 |
| abacus_cosm335 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.826782 | 0.830294 |   0.1 |
| abacus_cosm336 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.835986 | 0.839537 |   0.2 |
| abacus_cosm337 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.854755 | 0.858386 |   0.4 |
| abacus_cosm338 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.726801 | 0.729888 |  -0.4 |
| abacus_cosm339 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.743457 | 0.746615 |  -0.2 |
| abacus_cosm340 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.751910 | 0.755104 |  -0.1 |
| abacus_cosm341 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.760102 | 0.763331 |     0 |
| abacus_cosm342 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.768907 | 0.772173 |   0.1 |
| abacus_cosm343 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.777467 | 0.780769 |   0.2 |
| abacus_cosm344 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.794922 | 0.798299 |   0.4 |
| abacus_cosm345 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.836212 | 0.839764 |  -0.4 |
| abacus_cosm346 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.855375 | 0.859009 |  -0.2 |
| abacus_cosm347 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.865101 | 0.868776 |  -0.1 |
| abacus_cosm348 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.874526 | 0.878241 |     0 |
| abacus_cosm349 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.884657 | 0.888415 |   0.1 |
| abacus_cosm350 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.894505 | 0.898305 |   0.2 |
| abacus_cosm351 | w0waCDM modified gravity progression | 0.02242 | 0.1195 | 0.6745 | 2.1184e-09 | 0.9711 | 0.000 | 2.0328 | 1 | 0.00064420 | -0.846 | -0.581 | 0.914588 | 0.918473 |   0.4 |
| abacus_cosm400 | MuchoUchuu-matched (2026-12-02: ic.conf Planck 2018 + monofonIC defaults; 1 x 0.06 eV inside Omega_m; CLASS v3.2 + muchouchuu_mono_v3.pre; P_m x (delta_tot/delta_m)^2 at z = 2.5; Omega_Smooth = 0) | 0.022420145751 | 0.119353363012 | 0.6766 | 2.109737e-09 | 0.9665 | 0.000 | 2.046 | 1 | 0.000644201361 | -1 | 0.0 | 0.810200 | 0.813689 |  0.0 |

----

Further details about the cosmology choices:

Beyond the Planck2018 LCDM primary cosmology, we chose 4 other secondary cosmologies.
One was WMAP7, to have a large change in omega_m, H0, and sigma8.
Others were one wCDM, one high Neff, and one low S8.

wCDM: Chose w0=-0.7, wa=-0.5 to be an extreme thawing model.

Neff=3.70 cosmology: Took the chains from base_nnu_plikHM_TT_lowl_lowE_Riess18_post_BAO and averaged those in 3.595 < nnu < 3.90, chosen so that the weighted mean was 3.70.  Also standardized As to tau=0.0544.

Low sigma8: Opted to drop the amplitude by about 7.7%, to make sigma8(matter)=0.75.  This is a sizeable shift, but there's lots of ways to damp power.

Then we are doing a large grid of cosmologies to provide control of first and second
derivatives around the primary LCDM model.

For the grid of positive/negative excursions for linear derivatives around the baseline LCDM, we opted for the simplicity of 
rectalinear derivatives in ln(omega_b), ln(omega_c), ns, nrun, sigma8_m, w0.  Note that we treat sigma8_m, not As, as the independent variable,
in the expectation that this will keep large-scale structure closer to constant.  
For wa, we opt to hold w(z=0.333)=w0+0.25\*wa fixed, close to the mirage model.  
For Neff, the Planck chains suggested substantial degeneracies with omegac and ns, so we opt to move these two along
with Neff to stay close to the CMB degeneracy direction.

We added one extra simulation to be the paired opposite to the low-sigma8 secondary cosmology.

For the broader emulator set, we construct the unstructured grid as follows:  We place points on the surface 
of an 8-dimensional unit sphere,
denoting these v0..v7, then map them into the 8-dimensional parameter space by:

* sigma8cb = 0.811355 (1 + 0.12 v0 - 0.125 v4 + 0.06 u0), where u0 is another random number, uniform in [-1,1].

* omega_c = 0.1200 exp(0.100 v1 + 0.165 v6)

* ns = 0.9649 + 0.06 v2 + 0.05 v6

* omegab = 0.02237 exp(0.10 v3)

* w0 = -1.0 + 0.3 v4 -0.2 v5

* wa = 0.8 v5

* Nur = 2.0328 + 1.2 v6

* alpha_s = 0.05 v7

These parameter ranges were chosen to be relatively large (5-8 sigma) beyond today's CMB+LSS constraints, 
but it is important to note that most of an 8-d sphere is not close to the extreme in any one parameter, 
but rather 1/sqrt(8) of that extreme.

We have continued to have omega_c and ns vary with Nur, and w0 to vary with wa (so that variations in wa 
hold w(z=0.333) constant).  In addition, we opted to have sigma8 vary with w(0.333), not as much as a pure
wCDM fit to the CMB would imply, but to partially track that behavior.

Finally, we add extra +-6% scatter to sigma8.  Note that if we were holding the amplitude of the CMB anisotropies
fixed (and fixed tau), then our parameter variations would vary sigma8 quite a lot.  But we have not varied tau
or neutrino mass, so we want to allow some scatter in sigma8.

Next, we have to specify the distribution of points on the 8-d unit sphere.  We want to keep the points well 
separated, but also impose some constraints.  We seek to have some of the points sit in subspaces, so that
one doesn't have to be using the entire 8-dimensional space in all fits.  And we want to avoid most antipodal 
points, as these provide only redundant information about second derivatives (since we already have the linear
derivative set).  We also want to mildly exceed the number of simulations needed to constrain the second
derivatives, so that there is some ability to drop simulations for cross-validation.

We use 49 antipodal pairs of points on the sphere.  These are subject to the constraints below,
but otherwise are evolved from their random start to an electrostatic glass, resulting in a well
dispersed set of points.  The constraints:

a) The first 3 pairs are forced to be at the unit vectors in the v0, v1, and v2 directions, which
will map to individual extremal excursions in sigma8cb, omega_c, and ns.  We retain both points
of each pair in the grid, as these are particularly important directions.  In all cases below,
we keep only the first point of each pair.

b) The next 11 pairs sample only the v0..v3 directions and are constrained to have v4..v7 = 0, 
so that they will only sample sigma8cb, omega_c, ns, and omega_b.  
We note that the 4-dimensional space has 10 second derivatives, for which we're 
17 simulations (and 14 non-antipodal).

c) The next 14 pairs sample the v0..v5 directions, holding v6..v7 = 0.  These will add w0, wa
to the space.  This introduces 11 new second derivatives.

d) The next 14 pairs sample the v0..v3 + v6..7 directions, holding v4..v5 = 0.  These will add
Nur and alpha_s to the LCDM space.  Again, this introduces 11 new second derivatives.

e) The last 7 pairs sample the full space, and hence have excursions in w0, wa, Nur, and alpha_s.
This last subspace has 4 new second derivatives to measure.

The randomness of the starting point was subjected to some patterns on the sign of certain coordinates
in order to encourage a glass with better balance in 2-d projections.  This was judged simply by eye.

FLAMINGO-matched cosmologies (c202-c208, regenerated 2026-11-17; c208 added 2026-11-20):
These reproduce the linear inputs of the FLAMINGO simulations (Schaye et al. 2023) so that Abacus boxes with FLAMINGO's phases can be
compared with FLAMINGO directly. Full provenance, tests and recipe: FLAMINGO_cosm/FLAMINGO_MATCHING.md. Generator: FLAMINGO_cosm/make_flamingo_cosmologies.py.
The previous standard-pipeline versions of c202-c207 (one heavy neutrino, N_ur = 2.0328, rounded h and omegas, abacus_base.pre) were up to
3% off in P_cb (PlanckNu0p48Fix) and had a 0.46% stronger BAO amplitude. The old c202-c206 are kept in obsolete_c202-c206/ (README.txt there);
the old c207 was never on main.

| cosm | FLAMINGO model (DMO box) | sum m_nu | neutrino species | N_ur | h | sigma8_m (ours / paper) |
| ---- | ------------------------ | -------- | ---------------- | ---- | - | ----------------------- |
| c202 | Planck (Planck_DMO) | 0.06 eV | 1 x 0.06 eV | 2.0308 | 0.6732 | 0.8118 / 0.812 |
| c203 | PlanckNu0p12Var | 0.12 eV | 3 x 0.04 eV (degenerate) | 0.00441 | 0.6727 | 0.7990 / 0.800 |
| c204 | PlanckNu0p24Fix | 0.24 eV | 3 x 0.08 eV (degenerate) | 0.00441 | 0.6732 | 0.7677 / 0.769 |
| c205 | PlanckNu0p48Fix | 0.48 eV | 3 x 0.16 eV (degenerate) | 0.00441 | 0.6732 | 0.7086 / 0.709 |
| c206 | PlanckNu0p24Var | 0.24 eV | 3 x 0.08 eV (degenerate) | 0.00441 | 0.6623 | 0.7706 / 0.772 |
| c207 | D3A, FLAMINGO's fiducial (L1_m8/m9/m10_DMO) | 0.06 eV | 1 x 0.06 eV | 2.0308 | 0.681 | 0.8069 / 0.807 |
| c208 | LS8, low-S8 "lensing" cosmology (LS8_DMO) | 0.06 eV | 1 x 0.06 eV | 2.0308 | 0.682 | 0.7596 / 0.760 |

FLAMINGO-parameter cosmologies with AbacusAurora's CLASS settings (c302-c308, 2026-11-23):
c30N has exactly the cosmological parameters of c20N (CLASS.ini and cosm.def identical apart from the root and comments: same h, A_s, n_s,
omegas, N_ur and neutrino species; no h or A_s search), but its CLASS_power is computed with the standard AbacusAurora settings,
abacus_base.pre, instead of FLAMINGO's production settings, FLAMINGO_cosm/flamingo_prod.pre. Same CLASS binary (~/class_public, v2.9.0).
c20N vs c30N therefore isolates the effect of the CLASS settings alone. Use c20N to compare with FLAMINGO itself, c30N to compare with
the rest of the AbacusAurora suite, which uses abacus_base.pre.
Sims (2026-11-30): Simulations/FLAMINGO/flamingo_abacusclass_N2500/AbacusAurora_FLAMINGO_<model>_AbacusCLASS_N2500.par2, one per
c30N, each the c20N box of flamingo_nu_N2500/ with only the cosm.def include changed (same FLAMINGO.par2, Panphasia phases, outputs).

| | c202-c208 (FLAMINGO-matched) | c302-c308 (AbacusAurora CLASS settings) |
| - | --------------------------- | --------------------------------------- |
| settings file | FLAMINGO_cosm/flamingo_prod.pre | abacus_base.pre |
| recombination | RECFAST (CLASS v2.9 default, as FLAMINGO's monofonIC plugin) | HyRec (2011) |
| precision | FLAMINGO's monofonIC precision block | AbacusAurora's pk_ref-level block |
| YHe | 0.245421 | BBN |
| reionization | none | reio_camb, tau = 0.0544 |
| cosmological parameters, cosm.def | FLAMINGO's | identical |

Measured c30N / c20N - 1 in the linear P_cb(z = 1) inputs (details in FLAMINGO_cosm/FLAMINGO_MATCHING.md section 10): a BAO amplitude
b = +0.004 to +0.005 for every cosmology (HyRec + pk_ref, as found for c207); outside the BAO, <= 0.1% for the single-neutrino models
(c302, c307, c308) and rising to ~0.35% at k = 5 h/Mpc for the three-neutrino models (c303-c306); sigma8_cb +0.04% (1 nu) to +0.20% (c305).

- Parameters: h, Omega_cdm, Omega_b, N_ur and the neutrinos are taken at full precision from the active lines of each box's SWIFT
  parameter file (FLAMINGO_cosm/production_ymls/; FLAMINGO's Omega_m excludes neutrinos); omega_b = Omega_b h^2 and omega_cdm = Omega_cdm h^2
  are therefore not rounded. A_s and n_s are from the paper's Table 4 (4 digits); PlanckNu0p48Fix's A_s, n_s are assumed equal to Planck's.
- Neutrino convention. The 0.06 eV models have one massive neutrino. The 0.12/0.24/0.48 eV models have three equal-mass neutrinos, written as
  N_ncdm = 1 with deg_ncdm = 3 in CLASS.ini (FLAMINGO's ymls: N_nu = 1, deg_nu = 3, M_nu_eV = sum/3; identical to three separate species, to 1e-8 in P_cb).
  The omega_ncdm column is the TOTAL for the species, degeneracy included: omega_ncdm = deg * m / 93.13858 eV (CLASS's m/omega for T_ncdm = 0.71611).
  The table has no degeneracy column; deg_ncdm is in each CLASS.ini and the notes column.
- N_eff = 3.044 in all seven: N_ur = 2.0308 + 1.0132 (one massive species) or N_ur = 0.00441 + 3 x 1.0132 (three), with T_ncdm = 0.71611.
  The other Aurora cosmologies use N_ur = 2.0328 (N_eff = 3.046).
- CLASS settings: ~/class_public/class (v2.9.0, as for all Aurora cosmologies) with FLAMINGO_cosm/flamingo_prod.pre INSTEAD of
  abacus_base.pre. That file holds the settings FLAMINGO's monofonIC (3FA_CLASS plugin) passed to its CLASS (ohahn/class_public, v2.9.4):
  recombination = RECFAST (not HyRec), the plugin's precision block (k_per_decade 100, tol_perturb_integration 1e-8, ... instead of pk_ref),
  YHe = 0.245421, reio_none (no tau), Lambda as Omega_fld = 0; outputs and z list as abacus_base.pre (CLASS_power = z2_pk_cb, z = 1).
  The 2011 HyRec plus pk_ref precision of abacus_base.pre give a 0.46% stronger BAO amplitude than FLAMINGO's inputs.
- Validation: each CLASS_power agrees with FLAMINGO's production CLASS (v2.9.4 run exactly as the plugin passes the parameters) to <= 1e-5;
  for D3A also with FLAMINGO's actual production input spectrum (0.01% in sigma8). The three-neutrino models come out 0.06-0.18% below the
  paper's sigma8, which may mean slightly different A_s than the rounded Table 4 values (to be confirmed with W. Elbers).
- As for all Aurora cosmologies, Abacus uses CLASS_power at z = 1 (ZD_Pk_file_redshift = 1), with the neutrinos as a smooth component
  (Omega_Smooth = omega_ncdm/h^2). The species split therefore enters only through CLASS_power.
- Simulations: shared template Simulations/FLAMINGO/FLAMINGO.par2 (FLAMINGO's 1 Gpc box, all 79 FLAMINGO snapshot redshifts with all
  particles at the 13 full-particle ones) plus a resolution file FLAMINGO_N1024.def / FLAMINGO_N2500.def / FLAMINGO_N5000.def (site
  file, BoxSize, base.def + resolution-class template: LargeTemplate.par2 / none (Base) / HighRes.par2; then NP, CPD, NumZRanks, white
  noise), included before FLAMINGO.par2 by Simulations/FLAMINGO/flamingo_nu_N<NP>/AbacusAurora_FLAMINGO_<model>_N<NP>.par2. Phases: FLAMINGO's
  Panphasia noise, /flare/Abacus/helenshao/ICs/flamingo_panphasia_N4096/noise (FLAMINGO L1_m8's own noise grid; 1024^3 and 2500^3) or
  flamingo_panphasia_N8192 (5000^3). Production runs: NP = 2500^3.
- D3A vs c000: D3A is FLAMINGO's fiducial, the DES Y3 "3x2pt + All Ext" maximum posterior, not Planck 2018. Compared with c000 it has a higher h
  (0.681 vs 0.6736), lower Omega_m (0.306 vs 0.315), 0.75% higher omega_b, 1.1% lower omega_cdm, higher n_s (0.967 vs 0.9649) and a similar sigma8_m
  (0.8069 vs 0.8080), with the same 1 x 0.06 eV neutrino but N_ur = 2.0308 and the FLAMINGO CLASS settings above.

MuchoUchuu-matched cosmology (c400; 2026-11-30, remade 2026-12-02 with CLASS v3.2; to be confirmed with the MuchoUchuu team):
For the AbacusAurora comparison with MuchoUchuu (1 Gpc/h, monofonIC ICs; Simulations/MuchoUchuu/ic.conf and doc.md). Same idea as
c202-c208: reproduce the linear input of the other simulation, with that code's conventions. Full provenance, recipe and checks:
MuchoUchuu_cosm/MUCHOUCHUU_MATCHING.md.
- Parameters. ic.conf: Omega_m = 0.3111, Omega_b = 0.048975, H0 = 67.66, n_s = 0.9665, sigma_8 = 0.8102, transfer = CLASS at ztarget = 2.5,
  ZeroRadiation = true. Not set there, so monofonIC's defaults: one 0.06 eV neutrino (deg 1), N_ur = 2.046, YHe = 0.245401, T_cmb = 2.7255,
  k_p = 0.05. monofonIC counts the neutrino inside Omega_m: Omega_c = Omega_m - Omega_b - Omega_nu, Omega_nu = 0.06/(93.13861 h^2) = 0.001407205,
  so Omega_c = 0.260717795 (omega_cdm = 0.119353363). (Unlike FLAMINGO/SWIFT, whose Omega_m excludes neutrinos.)
- CLASS: v3.2.0, the CLASS that monofonIC builds (wullm/class_public, branch monofonic_compatible_dcdm, 6b53c19), compiled standalone as
  ~/class_public_v3.2/class with monofonIC's flags; settings MuchoUchuu_cosm/muchouchuu_mono_v3.pre = monofonIC's CLASS-plugin control file
  (input_class_parameters.ini) verbatim, plus Abacus outputs; recombination = v3.2's default (HyRec 2020), as in monofonIC.
  (Replaces the first version, CLASS v2.9 + a RECFAST copy of flamingo_prod.pre, whose P(k) was 0.18% above monofonIC's.)
- sigma8 = 0.8102 is TOTAL matter at z = 0, which monofonIC passes to CLASS: CLASS v3.2's own solve gives A_s = 2.109737124431e-09
  (sigma8_cb = 0.813689); the CLASS.ini gives this A_s, which reproduces the sigma8-input run to 5e-8.
- monofonIC's "matter" is CLASS's delta_tot (ClassEngine::getTk), which includes photons and massless neutrinos: ~9e-4 of the density at
  z = 2.5 and unperturbed on these scales, so its P(k) is 0.18% below CLASS's P_m. CLASS_power = P_m(k, z = 2.5) x (delta_tot/delta_m)^2
  (MuchoUchuu_cosm/make_c400_class_power.py); it matches monofonIC's own input_powerspec.txt (our monofonIC 2de3faa+, this ic.conf) to
  1.6e-6 on average and 1.8e-5 at most over 6e-3 < k < 20 h/Mpc. CLASS_transfer = abacus_cosm400.00_z3_tk.dat.
- Abacus inputs: ZD_Pk_file_redshift = 2.5. The neutrinos cluster with the CDM, as in MuchoUchuu's dark-matter-only particles (monofonIC
  uses delta_tot for its single species): Omega_Smooth = 0, ZD_f_cluster = 1, all of Omega_M = 0.3111 in the particles. Both are set by
  '# cosm.def:' lines in CLASS.ini, read by make_cosm_def.py. Abacus's background has no radiation (Cosmology.cpp: H^2 = Omega_m a^-3 +
  Omega_K a^-2 + Omega_X(a)), matching ZeroRadiation, and it scales CLASS_power from z = 2.5 with its own growth factor, as monofonIC
  does from ztarget to zstart.
- Confirmed with the MuchoUchuu team (2026-12-02): the 0.06 eV default neutrino was intended. Still to obtain: their monofonIC version
  (the 2020-08 NGENIC phase sign flip; its pinned CLASS and defaults), i.e. their monofonIC log, input_class_parameters.ini and
  input_powerspec.txt, and a halo catalog to check phases and orientation.
- Sims: Simulations/MuchoUchuu/ (MuchoUchuu_N1500.def / MuchoUchuu_N3456.def + MuchoUchuu.par2, boxes/AbacusAurora_MuchoUchuu_N<NP>.par2).
  Phases: their NGENIC noise (seed 63067, GridRes 4096), /flare/Abacus/helenshao/ICs/muchouchuu_ngenic_N4096/noise.

------

TODOs:

We need to define the re-blindable sample.

We plan to run fixed-amplitude sims, probably in 1 Gpc/h boxes, for the primary and secondary cosmologies.

Could run the cosmologies of the recent ANL big runs as abacus_cosm019..021.

We are considering doing one or more large scale-free runs.

We could add more emulator sims, e.g., to the interior of the sphere.

We would like to include a BDE model; needs mild code development.  

We'd like to include one or more runs with neutrinos treated in the LRA; needs substantial code development.

We'd like to consider an f_NL!=0 run; needs moderate code development.

Three-degenerate-neutrino versions of the c000-based neutrino progressions (c262-c267, 2026-11-20):
c262-c267 are c211, c212, c214, c215, c217 and c218 with the same total neutrino mass split into three equal-mass species
(N_ncdm = 1, deg_ncdm = 3, omega_ncdm = the species total) instead of one heavy species, and N_ur = 0.00641 instead of 2.0328 so that
N_eff stays 3.046 (3 x 1.0132 + 0.00641), as in c000. omega_b, omega_cdm, omega_ncdm, n_s and alpha_s are unchanged. c211-c218 are not
modified.

Conventions (all as c211-c218 and the rest of the AbacusAurora emulator suite, except the neutrino population):
- CLASS: ~/class_public (abacusorg fork, v2.9.0, 6cf8e384), run as `class <root>.ini ../abacus_base.pre`; classy from the same commit for
  the h and A_s searches.
- abacus_base.pre (the AbacusAurora standard, NOT FLAMINGO's flamingo_prod.pre): recombination = HyRec (2011), YHe = BBN, reionization
  reio_camb with tau_reio = 0.0544, T_cmb = 2.7255, AbacusAurora's pk_ref-level precision block (tol_perturb_integration = 1e-6,
  k_step_sub = 0.015, l_max_ncdm = 50, ncdm_fluid_approximation = 3, ...), P_k_max = 50 h/Mpc, outputs at z = 0, 1, 3, 7, 49.
- Neutrinos: N_ncdm = 1 with deg_ncdm = 3 (three equal-mass species: 3 x 0.04 eV for 0.12 eV, 3 x 0.08 eV for 0.24 eV), omega_ncdm =
  the total (0.0012884 or 0.0025768, as in c21x), N_ur = 0.00641 so N_eff = 3.046. (c211-c218: one heavy species, N_ur = 2.0328.)
- Matching: theta_s = c000's (h searched) and sigma8_cb(z = 0) = the base cosmology's (A_s calibrated), as for c211-c218; see below.
- Abacus inputs: CLASS_power = P_cb at z = 1 with ZD_Pk_file_redshift = 1.0; CLASS_transfer = the z = 1 transfer functions; cosm.def
  from make_cosm_def.py (H0, Omega_M, Omega_Smooth = omega_ncdm/h^2, ...). Inside Abacus the neutrinos are a smooth component
  (Omega_Smooth), so the mass split enters the N-body run only through CLASS_power, H0 and N_ur.
- Sims: EmulatorSlim / EmulatorSlim0p5 templates (box 1215 Mpc/h, NP = 4480^3, CPD 1125, Abacus seeds ph310-ph312), with the same
  seeds as the c21x par2s (Simulations/phaseC/).

Why h and A_s were solved again. c211-c218 are not defined by fixed h and A_s but by two matching conditions, and the same two define c262-c267:
- theta_s (the CMB acoustic angle) equal to c000's, 100 theta_s = 1.041533; h is the parameter tuned to meet it (util/H0_search.py);
- sigma8_cb(z = 0) equal to the base cosmology's: c000 (0.811355) for c262/c263, c004 (0.753159) for c264/c265, c116 (0.869782) for
  c266/c267; A_s is the parameter tuned to meet it (util/calibrate_A_s.py).
CLASS computes theta_s and sigma8_cb from the inputs. Changing the mass split (and N_ur with it) changes the expansion history and the
CDM+baryon transfer function slightly, so with c21x's h and A_s the new models would miss both targets, mostly sigma8_cb: at fixed A_s,
three 0.04 eV (0.08 eV) neutrinos give ~0.5% more sigma8_cb than one 0.12 eV (0.24 eV) neutrino. (Lighter neutrinos become
non-relativistic later, so they suppress the growth of CDM+baryon structure for a shorter time.) Re-solving h and A_s keeps every c26x on
the same theta_s and sigma8_cb as its c21x partner, so the mass split is the only physical difference between the pair.

Run: cd util && python run_class.py --table ../Cosmologies/neutrino_degen_grid --glass neutrino_degen_glass.dat (staging table
Cosmologies/neutrino_degen_grid; classy from ~/class_public, the same commit as the class binary). Results:

| new | copies | neutrinos | h (c21x) | A_s (c21x) | A_s change | 100 theta_s | sigma8_cb (target) | N_eff |
| --- | ------ | --------- | -------- | ---------- | ---------- | ----------- | ------------------ | ----- |
| c262 | c211 | 3 x 0.04 eV | 0.6686 (0.668) | 2.1249e-09 (2.1442e-09) | -0.90% | 1.041516 | 0.811353 (0.811355) | 3.04601 |
| c263 | c212 | 3 x 0.08 eV | 0.6573 (0.6573) | 2.2470e-09 (2.2738e-09) | -1.18% | 1.041510 | 0.811359 (0.811355) | 3.04601 |
| c264 | c214 | 3 x 0.04 eV | 0.6686 (0.668) | 1.8310e-09 (1.8476e-09) | -0.90% | 1.041516 | 0.753156 (0.753159) | 3.04601 |
| c265 | c215 | 3 x 0.08 eV | 0.6573 (0.6573) | 1.9362e-09 (1.9593e-09) | -1.18% | 1.041510 | 0.753159 (0.753159) | 3.04601 |
| c266 | c217 | 3 x 0.04 eV | 0.6686 (0.668) | 2.4420e-09 (2.4641e-09) | -0.90% | 1.041516 | 0.869788 (0.869782) | 3.04601 |
| c267 | c218 | 3 x 0.08 eV | 0.6573 (0.6573) | 2.5822e-09 (2.6130e-09) | -1.18% | 1.041510 | 0.869774 (0.869782) | 3.04601 |

- sigma8_cb is within 1e-5 of the target and 100 theta_s within 2e-5 of c000's for all six.
- The A_s change (-0.9% for 0.12 eV, -1.2% for 0.24 eV) is the main effect of the mass split at fixed sigma8_cb.
- h is unchanged for 0.24 eV. For 0.12 eV it moves from c211's 0.668 to 0.6686, partly because c211's h was kept to 3 decimals and the
  new search to 4; the split's own effect on theta_s at fixed h is small and was not isolated.
- An alternative convention, not made: copy c21x's h and A_s and change only the split. That isolates the split at fixed inputs but puts
  sigma8_cb ~0.45% above the targets (~0.9% in P(k)).
- Sims: Simulations/phaseC/AbacusAurora_emulatorslim_c26[2-7]_ph310.par2 and AbacusAurora_emulatorslim0p5_c26[2-7]_ph31[12].par2, the
  same templates and seeds as the c21x par2s, so each c26x box is phase-matched to its c21x partner and to the c000/c004/c116 base runs.
