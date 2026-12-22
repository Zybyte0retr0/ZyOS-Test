#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
image=$(awk '$2 ~ /^ZyOS-.*\.iso$/ {print $2}' ISO-SHA256.txt)
[[ "$image" =~ ^ZyOS-[a-zA-Z0-9.-]+-x86_64\.iso$ && ! -e "$image" ]]
grep -F "  $image.part" SHA256SUMS.txt | sha256sum -c -
tmp=$(mktemp ./.zyos.XXXXXX)
trap 'rm -f "$tmp"' EXIT
cat "$image".part[0-9][0-9][0-9] > "$tmp"
test "$(sha256sum "$tmp" | cut -d' ' -f1)" = "$(cut -d' ' -f1 ISO-SHA256.txt)"
mv -n "$tmp" "$image"
sha256sum -c ISO-SHA256.txt
