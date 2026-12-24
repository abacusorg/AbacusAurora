#!/bin/bash
# Move finished SimDirectories into the archive area, /flare/Abacus/AbacusAurora.
#
# Meant for after cleanup_sims.sh, which leaves each SimDirectory read-only.
# Moving a directory to a new parent rewrites its ".." entry, so the kernel
# wants write permission on the directory itself (as well as on both parents).
# We open it (u+w on the top directory only), mv, and put its mode back as it
# was.  Nothing below the top directory is touched.
#
# A move is a rename within one filesystem; across filesystems mv would copy
# and then delete, and the delete fails in a read-only tree halfway through.
# So a sim on a different filesystem from the destination is skipped, as is
# one whose name already exists there.
#
# Usage: move_sims.sh [-n] <simdir> [simdir ...]
#   -n   say what would be done, and touch nothing
#
# Exits nonzero if any named sim was not moved.

set -euo pipefail

dest=/flare/Abacus/AbacusAurora

usage() {
    echo "usage: move_sims.sh [-n] <simdir> [simdir ...]" >&2
    exit 2
}

dryrun=0
simdirs=()
while (( $# )); do
    case $1 in
        -n)         dryrun=1; shift ;;
        -h|--help)  usage ;;
        --)         shift; simdirs+=("$@"); break ;;
        -*)         echo "error: unknown option '$1'" >&2; usage ;;
        *)          simdirs+=("$1"); shift ;;
    esac
done
(( ${#simdirs[@]} )) || usage

if [[ ! -d $dest || ! -w $dest ]]; then
    echo "error: $dest is not a directory we can write to" >&2
    exit 1
fi
dest_dev=$(stat -L -c %d "$dest")

nmoved=0 nskipped=0
for src in "${simdirs[@]}"; do
    src=${src%/}
    name=$(basename "$src")
    target=$dest/$name

    if [[ -L $src || ! -d $src ]]; then
        echo "skip $src: not a directory" >&2
        nskipped=$((nskipped + 1)); continue
    fi
    if [[ $src -ef $target ]]; then
        echo "skip $src: already in $dest" >&2
        nskipped=$((nskipped + 1)); continue
    fi
    if [[ -e $target || -L $target ]]; then
        echo "skip $src: $target already exists" >&2
        nskipped=$((nskipped + 1)); continue
    fi
    if [[ $(stat -c %d "$src") != "$dest_dev" ]]; then
        echo "skip $src: on a different filesystem from $dest" >&2
        nskipped=$((nskipped + 1)); continue
    fi
    if [[ ! -w $(dirname "$src") ]]; then
        echo "skip $src: cannot write its parent, $(dirname "$src")" >&2
        nskipped=$((nskipped + 1)); continue
    fi

    mode=$(stat -c %a "$src")
    if (( dryrun )); then
        echo "would move $src -> $target  (mode $mode kept)"
        continue
    fi

    chmod u+w "$src"
    if mv -T -- "$src" "$target"; then
        chmod "$mode" "$target"
        echo "moved $src -> $target"
        nmoved=$((nmoved + 1))
    else
        chmod "$mode" "$src"
        echo "skip $src: mv failed" >&2
        nskipped=$((nskipped + 1))
    fi
done

echo
echo "$( (( dryrun )) && echo 'would move' || echo moved ) $(( dryrun ? ${#simdirs[@]} - nskipped : nmoved )), skipped $nskipped"
(( nskipped == 0 ))
