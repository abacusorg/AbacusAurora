#!/bin/bash
# Build the mt64 white-noise tools next to this script:
#   mt64_noise_slabs      serial slab writer (tests, small N0)
#   mt64_noise_slabs_mpi  the same with -DUSE_MPI (ranks share the y slabs), used by pbs_biguchuu_noise.sh
#   mt64_noise_cube       complex128 cube of the modes |f| < H, for the IC checks
# Usage: bash build.sh   (needs gcc and mpicc on PATH, as on the Aurora login and compute nodes)
set -euo pipefail
cd "$(dirname "$0")"
gcc   -O2 -o mt64_noise_slabs     mt64_noise_slabs.c mt64.c -lm
mpicc -O2 -DUSE_MPI -o mt64_noise_slabs_mpi mt64_noise_slabs.c mt64.c -lm
gcc   -O2 -o mt64_noise_cube      mt64_noise_cube.c  mt64.c -lm
ls -l mt64_noise_slabs mt64_noise_slabs_mpi mt64_noise_cube
