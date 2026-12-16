#!/bin/bash
#PBS -N abacus_derivs
#PBS -A Abacus
#PBS -q capacity
#PBS -l select=1
#PBS -l walltime=24:00:00
#PBS -l filesystems=home:flare
#PBS -j oe
#
# Far-field derivatives for one CPD (Order 8, NearFieldRadius 2, DerivativeExpansionRadius 8, as base.def), made as abacus.py's
# make_derivatives() would at run time (create_derivatives, then the float32 copy of convert_derivs_to_float32.py), but ahead of the run on
# one node so a large allocation does not wait on it. Written to $OUT; copy the deriv32_* directory into /flare/Abacus/Derivatives
# (DerivativesDirectory = $ABACUS_RESOURCE_ROOT/Derivatives) afterwards.
#   qsub -v CPD=1215 -o /flare/Abacus/helenshao/Derivatives/derivs_1215.log pbs_derivatives.sh
set -eo pipefail
: "${CPD:?qsub -v CPD=<cpd>}"
CODE=${CODE:-/home/helenshao/abacus-store/25e7b5d9b4044456c549a4f695dfe2839ed93f45}
OUT=${OUT:-/flare/Abacus/helenshao/Derivatives}
EXE=$CODE/build/src/Derivatives/create_derivatives
TAG=${CPD}_8_2_8
D64=$OUT/deriv64_$TAG
D32=$OUT/deriv32_$TAG
nexp=$((CPD / 2 + 1))
[[ -x $EXE ]] || { echo "$EXE missing" >&2; exit 2; }
[[ -e /flare/Abacus/Derivatives/deriv32_$TAG ]] && { echo "/flare/Abacus/Derivatives/deriv32_$TAG already exists" >&2; exit 2; }
mkdir -p "$D64" "$D32"
cp -n "$CODE"/build/src/Derivatives/AD32_*.dat "$D64/"
cd "$D64"
echo "=== create_derivatives $CPD 8 2 8 on $(hostname), code $CODE, start $(date)"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-104} OMP_PROC_BIND=spread OMP_PLACES=cores
t0=$SECONDS
"$EXE" "$CPD" 8 2 8
echo "=== create_derivatives done after $((SECONDS - t0)) s $(date)"
n64=$(ls fourierspace_${TAG}_* | wc -l)
[[ $n64 -eq $nexp ]] || { echo "deriv64: $n64 files, expect $nexp" >&2; exit 1; }
python3 - "$D64" "$D32" "$TAG" "$nexp" <<'PY'
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
d64, d32, tag, n = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
def conv(i):
    a = np.fromfile(d64 / f"fourierspace_{tag}_{i}", np.float64).astype(np.float32)
    assert np.isfinite(a).all(), i
    a.tofile(d32 / f"fourierspace_float32_{tag}_{i}")
with ThreadPoolExecutor(32) as ex:
    list(ex.map(conv, range(n)))
print(f"float32 copies: {len(list(d32.glob('fourierspace_float32_*')))} of {n}")
PY
n32=$(ls "$D32"/fourierspace_float32_${TAG}_* | wc -l)
[[ $n32 -eq $nexp ]] || { echo "deriv32: $n32 files, expect $nexp" >&2; exit 1; }
du -sh "$D64" "$D32"
echo "done: copy with  cp -r $D32 /flare/Abacus/Derivatives/  (and optionally $D64)"
