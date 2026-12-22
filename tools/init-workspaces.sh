#!/bin/sh
# Create this installation's registry, WORKSPACES.md, from WORKSPACES.example.md.
# Safe to repeat and to run twice at once: an existing registry is never changed.
set -eu
root=$(CDPATH= cd -P -- "$(dirname -- "$0")/.." && pwd)
registry=$root/WORKSPACES.md
exists() { [ -e "$registry" ] || [ -L "$registry" ]; }
if exists; then echo "$registry exists; left unchanged"; exit 0; fi
new=$(mktemp "$root/.WORKSPACES.XXXXXX")
trap 'rm -f "$new"' EXIT
cat "$root/WORKSPACES.example.md" > "$new"
chmod 644 "$new"
# ln fails when the name exists, so no other process can be overwritten.
if ln "$new" "$registry" 2>/dev/null; then
	echo "$registry created"
elif exists; then
	echo "$registry exists; left unchanged"
else
	echo "cannot create $registry" >&2; exit 1
fi
