#!/bin/sh
# Preventive storage check (POLICY.md section 6). Exit 1 when below the floor.
#   disk-check.sh [build-dir [budget-GiB]]
# Floors: AROS_DISK_MIN_GIB (default 50) on /, AROS_HOST_MIN_GIB (default 20)
# on the Windows volume holding the WSL disk (/mnt/c).
min=${AROS_DISK_MIN_GIB:-50}; hostmin=${AROS_HOST_MIN_GIB:-20}; rc=0
free_gib() { df -Pk "$1" 2>/dev/null | awk 'NR==2 {print int($4 / 1048576)}'; }
f=$(free_gib /)
[ -n "$f" ] && [ "$f" -lt "$min" ] && { echo "disk-check: / has ${f} GiB free, floor ${min} GiB" >&2; rc=1; }
if [ -d /mnt/c ]; then
    h=$(free_gib /mnt/c)
    [ -n "$h" ] && [ "$h" -lt "$hostmin" ] && { echo "disk-check: Windows C: has ${h} GiB free, floor ${hostmin} GiB (WSL disk lives there)" >&2; rc=1; }
fi
if [ -n "$1" ] && [ -d "$1" ]; then
    budget=${2:-50}
    used=$(du -xsk "$1" | awk '{print int($1 / 1048576)}')
    [ "$used" -gt "$budget" ] && { echo "disk-check: $1 uses ${used} GiB, budget ${budget} GiB" >&2; rc=1; }
fi
exit $rc
