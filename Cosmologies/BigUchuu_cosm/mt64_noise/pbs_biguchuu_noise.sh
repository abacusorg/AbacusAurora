#!/bin/bash
#PBS -N biguchuu_fnl_noise
#PBS -A Abacus
#PBS -q capacity
#PBS -l select=16
#PBS -l place=scatter
#PBS -l walltime=02:00:00
#PBS -l filesystems=home:flare
#PBS -j oe
#PBS -o /flare/Abacus/helenshao/ICs/biguchuu_mt64_localfnl_seed24548_N14580/pbs_biguchuu_noise.log
#
# BigUchuu white noise: Ishiyama's 2LPTic mt64, -DLOCAL_FNL build at Fnl = 0 (--local-fnl; BigUchuu's convention, from Tomo's z = 13.9
# halos, 2026-12-13; the Gaussian-convention set of job 9187772 in biguchuu_mt64_seed24548_N14580 is NOT BigUchuu's), Seed 24548,
# all modes of N0 = 14580 (no truncation), float32 k-space
# slabs output_k_space_slab_y.{0..7290} with k_z fastest, read by Zeldovich-MPI with ZD_WhiteNoiseLayout = "xfast"
# (Simulations/BigUchuu/BigUchuu.par2). 7291 x 1.70 GB = 12.4 TB.
# Cost (login-node test, 2026-12-10): 13 s and 5.8 GB per slab, so ~26 core-hours; 16 nodes x 48 ranks = 768 ranks, ~10 slabs each.
# Build first (bash build.sh), then submit from this directory:
#   jid=$(qsub pbs_biguchuu_noise.sh); qsub -W depend=afterok:$jid pbs_biguchuu_noise_sha256.sh
set -eo pipefail

HERE=${HERE:-$PBS_O_WORKDIR}
EXE=$HERE/mt64_noise_slabs_mpi
OUT=/flare/Abacus/helenshao/ICs/biguchuu_mt64_localfnl_seed24548_N14580
SEED=24548
N0=14580
RANKS_PER_NODE=48

[[ -x $EXE && -x $HERE/mt64_noise_slabs ]] || { echo "$EXE missing: run build.sh in $HERE first" >&2; exit 2; }
[[ -e $OUT/noise ]] && { echo "$OUT/noise exists; move it aside first" >&2; exit 2; }
mkdir -p "$OUT/noise" "$OUT/code"
cp "$HERE"/mt64_noise_slabs "$HERE"/mt64_noise_slabs.c "$HERE"/mt64.c "$HERE"/mt64.h "$HERE"/build.sh "$HERE"/pbs_biguchuu_noise*.sh "$EXE" "$OUT/code/"
NNODES=$(wc -l < "$PBS_NODEFILE")
NRANKS=$((NNODES * RANKS_PER_NODE))
{
    date
    echo "host $(hostname)  job ${PBS_JOBID:-none}  nodes $NNODES  ranks $NRANKS  image $(basename "$(readlink -f /opt/aurora/default)")"
    echo "seed $SEED  N0 $N0  float32  LOCAL_FNL convention (--local-fnl)  no truncation  k_z fastest (ZD_WhiteNoiseLayout = \"xfast\")"
    echo "code: $HERE at $(git -C "$HERE" rev-parse HEAD 2>/dev/null || echo unknown)$(git -C "$HERE" diff --quiet HEAD -- . 2>/dev/null || echo ' (uncommitted changes)')"
    sha256sum "$OUT"/code/mt64_noise_slabs.c "$OUT"/code/mt64.c
} > "$OUT/provenance.txt"

# Self-test: the MPI build on all ranks must write the same N0 = 256 slabs as the serial build.
ST=$OUT/selftest_N256
rm -rf "$ST"; mkdir -p "$ST/serial" "$ST/mpi"
"$HERE/mt64_noise_slabs" $SEED 256 "$ST/serial/s" --float --local-fnl 2> "$ST/serial.log"
mpiexec -n $NRANKS --ppn $RANKS_PER_NODE --depth=1 --cpu-bind depth "$EXE" $SEED 256 "$ST/mpi/s" --float --local-fnl 2> "$ST/mpi.log"
if diff -rq "$ST/serial" "$ST/mpi" > "$ST/diff.txt" && [[ $(ls "$ST/mpi" | wc -l) -eq 129 ]]; then
    echo "self-test: MPI ($NRANKS ranks) == serial for N0 = 256" | tee -a "$OUT/provenance.txt"
    rm -rf "$ST"
else
    echo "self-test failed: see $ST" | tee -a "$OUT/provenance.txt" >&2
    exit 1
fi

echo "=== mt64_noise_slabs start $(date)"
t0=$SECONDS
set +e
mpiexec -n $NRANKS --ppn $RANKS_PER_NODE --depth=1 --cpu-bind depth \
    bash -c 'ulimit -c 0; exec "$0" "$@"' "$EXE" $SEED $N0 "$OUT/noise/output_k_space_slab" --float --local-fnl > "$OUT/mt64_noise_slabs.log" 2>&1
rc=$?
set -e
echo "=== mt64_noise_slabs rc=$rc after $((SECONDS - t0)) s $(date)" | tee -a "$OUT/provenance.txt"

nexp=$((N0 / 2 + 1))
size=$((N0 * N0 * 8))
cd "$OUT/noise"
nslab=$(ls output_k_space_slab_y.* 2>/dev/null | grep -vc '\.tmp$' || true)
ntmp=$(ls 2>/dev/null | grep -c '\.tmp$' || true)
nbad=$(find . -name "output_k_space_slab_y.*" ! -name "*.tmp" ! -size ${size}c | wc -l)
echo "slabs: $nslab (expect $nexp), wrong size: $nbad (expect 0, size $size B), leftover .tmp: $ntmp" | tee -a ../provenance.txt
if [[ $rc -eq 0 && $nslab -eq $nexp && $nbad -eq 0 && $ntmp -eq 0 ]]; then
    echo "slabs complete; checksums follow in pbs_biguchuu_noise_sha256.sh"
    exit 0
fi
echo "slabs incomplete" >&2
exit 1
