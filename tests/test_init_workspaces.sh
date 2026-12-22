#!/bin/sh
# A new installation gets an empty registry; an existing one is never changed.
set -eu
source=$(CDPATH= cd -P -- "$(dirname -- "$0")/.." && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $1" >&2; exit 1; }
root=$tmp/aros-sdk
mkdir -p "$root/tools"
cp "$source/.gitignore" "$source/WORKSPACES.example.md" "$root/"
cp "$source/tools/init-workspaces.sh" "$root/tools/"
git init -q "$root"

for i in 1 2 3 4 5 6 7 8; do "$root/tools/init-workspaces.sh" & done > "$tmp/log"
wait
[ "$(grep -c ' created$' "$tmp/log")" = 1 ] || fail "concurrent starts must create it once"
cmp -s "$root/WORKSPACES.md" "$root/WORKSPACES.example.md" || fail "content differs from the template"

echo "| local entry |" >> "$root/WORKSPACES.md"
cp "$root/WORKSPACES.md" "$tmp/before"
"$root/tools/init-workspaces.sh" > /dev/null
cmp -s "$root/WORKSPACES.md" "$tmp/before" || fail "an existing registry was changed"

: > "$root/WORKSPACES.md"
"$root/tools/init-workspaces.sh" > /dev/null
[ ! -s "$root/WORKSPACES.md" ] || fail "an existing empty registry was changed"

rm "$root/WORKSPACES.md"; ln -s missing "$root/WORKSPACES.md"
"$root/tools/init-workspaces.sh" > /dev/null
[ -L "$root/WORKSPACES.md" ] || fail "an existing link was replaced"

touch "$root/WORKSPACES.md.bak"; mkdir "$root/local"; touch "$root/local/note"
git -C "$root" status --short --untracked-files=all | grep -E 'WORKSPACES\.md|local/' && fail "local state is not ignored"
[ -z "$(find "$root" -name '.WORKSPACES.*')" ] || fail "temporary file left behind"
echo PASS
