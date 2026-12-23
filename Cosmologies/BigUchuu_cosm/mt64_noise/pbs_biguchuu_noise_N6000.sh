#!/bin/bash
#PBS -N biguchuu_fnl_noise_N6000
#PBS -A Abacus
#PBS -q debug
#PBS -l select=2
#PBS -l place=scatter
#PBS -l walltime=00:45:00
#PBS -l filesystems=home:flare
#PBS -j oe
#PBS -o /flare/Abacus/helenshao/ICs/biguchuu_mt64_localfnl_seed24548_N6000/pbs_biguchuu_noise_N6000.log
#
# BigUchuu white noise for the 6000^3 (Large class) box, Simulations/BigUchuu/BigUchuu_N6000.def: as pbs_biguchuu_noise.sh (Ishiyama's
# 2LPTic mt64, -DLOCAL_FNL build at Fnl = 0 via --local-fnl, Seed 24548, float32 k-space slabs, k_z fastest = ZD_WhiteNoiseLayout "xfast")
# but N0 = 6000: 3001 x 288 MB = 0.86 TB. N-GenIC nesting makes these equal to the N0 = 14580 slabs on all shared modes (|f| < 3000);
# Zeldovich-MPI could crop the 14580 set instead, but would read 5.1 TB of it.
# Also computes the checksums and makes the slabs read-only (the work of pbs_biguchuu_noise_sha256.sh), so one job does everything
# (debug allows one queued job per user). Cost: ~2.5 s and ~1 GB per slab per rank, 2 nodes x 48 ranks -> ~32 slabs per rank.
# Fits debug (<= 2 nodes, 1 h); if debug is busy: qsub -q debug-scaling pbs_biguchuu_noise_N6000.sh
# Build first (bash build.sh), then submit from this directory (the -o directory must exist):
#   mkdir -p /flare/Abacus/helenshao/ICs/biguchuu_mt64_localfnl_seed24548_N6000 && qsub pbs_biguchuu_noise_N6000.sh
set -eo pipefail

HERE=${HERE:-$PBS_O_WORKDIR}
EXE=$HERE/mt64_noise_slabs_mpi
OUT=/flare/Abacus/helenshao/ICs/biguchuu_mt64_localfnl_seed24548_N6000
SEED=24548
N0=6000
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
if [[ ! ( $rc -eq 0 && $nslab -eq $nexp && $nbad -eq 0 && $ntmp -eq 0 ) ]]; then
    echo "slabs incomplete" >&2
    exit 1
fi
echo "=== sha256 start $(date)"
ls output_k_space_slab_y.* | xargs -P 64 -n 16 sha256sum | sort -k2 -V > ../noise_sha256.txt
echo "=== sha256 done $(date): $(wc -l < ../noise_sha256.txt) entries" | tee -a ../provenance.txt
chmod a-w output_k_space_slab_y.* && chmod a-w .
echo "slabs complete and read-only; checksums in $OUT/noise_sha256.txt"
