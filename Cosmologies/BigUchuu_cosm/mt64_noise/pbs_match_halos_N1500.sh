#!/bin/bash
#PBS -N biguchuu_halo_match
#PBS -A Abacus
#PBS -q capacity
#PBS -l select=1
#PBS -l walltime=03:00:00
#PBS -l filesystems=home:flare
#PBS -j oe
#PBS -o /home/helenshao/InitialConditions/AbacusAurora-run-uchuu-test/untracked/mt64_noise/halo_match_N1500_z2.95.log
#
# Halo-by-halo match of the 1500^3 BigUchuu LOCAL_FNL run (all particles at z = 2.950695) with Tomo's snapshot-018 Rockstar hosts.
#   qsub -W depend=afterok:<sim job> pbs_match_halos_N1500.sh
set -eo pipefail
R=/home/helenshao/InitialConditions/AbacusAurora-run-uchuu-test
cd $R
export MPLBACKEND=Agg NUMBA_CACHE_DIR=$R/untracked/mt64_noise/numba_cache
free -g | head -2
S=$(ls -d /flare/Abacus/helenshao/AbacusAurora_BigUchuu_fnl_z2.95_N1500/subsamples/z2.95*)
echo "slice: $S"
~/InitialConditions/abacus/.venv/bin/python3 -u Cosmologies/BigUchuu_cosm/mt64_noise/match_halos_hlist.py \
    "$S" 1 1500 4000 \
    /flare/Abacus/helenshao/external/BigUchuu_hlist_018/hosts_018_M1e12.npy 2.95 untracked/mt64_noise/halo_match_N1500_z2.95
