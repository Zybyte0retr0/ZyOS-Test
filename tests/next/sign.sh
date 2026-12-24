#!/bin/bash
# Prova linux/sign com chaves descartáveis: assina, recusa chave errada ou ausente
# e reprova arquivo alterado. Nenhuma chave real participa.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# "! comando" não interrompe o script com set -e; esta função interrompe.
refuse() { if "$@" >/dev/null 2>&1; then echo "Deveria ter recusado: $*" >&2; exit 1; fi; }
bash "$root/scripts/signing-key.sh" "$work/a" >/dev/null
bash "$root/scripts/signing-key.sh" "$work/b" >/dev/null
refuse bash "$root/scripts/signing-key.sh" "$work/a"
refuse bash "$root/scripts/signing-key.sh" "$root/chave-teste"
test ! -e "$root/chave-teste"
mkdir "$work/r"
cd "$work/r"
head -c 200000 /dev/urandom >ZyOS-0-x86_64.iso
sha256sum ZyOS-0-x86_64.iso | tee ISO-SHA256.txt >SHA256SUMS.txt
export ZYOS_PUBLIC_KEY=$work/nenhuma.asc
bash "$root/linux/sign" . | grep -q 'sem assinatura digital'
test -z "$(ls ./*.asc 2>/dev/null)"
export ZYOS_PUBLIC_KEY=$work/a/cezbyte-release.asc
refuse bash "$root/linux/sign" .
refuse env ZYOS_SIGNING_KEY="$(cat "$work/b/SECRETA-nao-compartilhe.asc")" bash "$root/linux/sign" .
test -z "$(ls ./*.asc 2>/dev/null)"
out=$(ZYOS_SIGNING_KEY=$(cat "$work/a/SECRETA-nao-compartilhe.asc") bash "$root/linux/sign" . 2>&1)
refuse grep -q 'PRIVATE KEY' <<<"$out"
test "$(ls ./*.asc | wc -l)" = 3
export GNUPGHOME=$work/home
mkdir -m700 "$GNUPGHOME"
gpg --batch --quiet --import "$ZYOS_PUBLIC_KEY"
for file in *.asc; do gpg --batch --quiet --verify "$file" "${file%.asc}" 2>/dev/null; done
printf x >>ZyOS-0-x86_64.iso
refuse gpg --batch --quiet --verify ZyOS-0-x86_64.iso.asc ZyOS-0-x86_64.iso
echo 'OK · assinatura das versões'
