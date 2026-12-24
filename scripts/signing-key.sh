#!/bin/bash
# Cria a chave que assina as ISOs do ZyOS. Rode no seu computador, uma única vez.
# Uso: bash signing-key.sh [pasta]   (padrão: ~/zyos-chave)
set -euo pipefail
umask 077
dest=${1:-$HOME/zyos-chave}
command -v gpg >/dev/null || { echo 'Instale o GnuPG. No Windows, o Git Bash já traz o gpg.' >&2; exit 1; }
if [[ -e $dest ]]; then
    echo "$dest já existe. Nada foi alterado: uma chave em uso não pode ser trocada por engano." >&2
    exit 1
fi
mkdir -p "$dest"
if git -C "$dest" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    rmdir "$dest"
    echo 'Escolha uma pasta fora de um repositório Git, para a chave secreta nunca ser enviada.' >&2
    exit 1
fi
GNUPGHOME=$(mktemp -d)
export GNUPGHOME
trap 'gpgconf --kill gpg-agent 2>/dev/null || true; rm -rf "$GNUPGHOME"' EXIT
gpg --batch --quiet --passphrase '' --quick-generate-key 'CEZBYTE ZyOS Release' ed25519 sign 3y 2>/dev/null
fpr=$(gpg --batch --with-colons --list-secret-keys 2>/dev/null | awk -F: '$1 == "fpr" {print $10; exit}')
gpg --batch --armor --export-secret-keys "$fpr" >"$dest/SECRETA-nao-compartilhe.asc"
cp "$GNUPGHOME/openpgp-revocs.d/$fpr.rev" "$dest/SECRETA-revogacao.asc"
gpg --batch --armor --export "$fpr" >"$dest/cezbyte-release.asc"
echo "Chave criada em $dest"
echo "Impressão digital: $fpr"
echo 'Próximos passos: docs/ASSINATURA.md'
