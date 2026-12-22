#!/usr/bin/env bash
# Testa somente a montagem dos comandos usando executáveis fictícios.
set -euo pipefail
base=$(cd "$(dirname "$0")" && pwd)
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cat >"$d/check" <<'END'
#!/usr/bin/env bash
printf '%s' "${0##*/}"
printf '|%s' "$@"
END
chmod +x "$d/check"
for program in steam lutris heroic gamemoderun mangohud chromium; do
  ln -s check "$d/$program"
done
export PATH="$d:$PATH"
launch() { bash "$base/zyos-play" "$@"; }
for game in steam lutris heroic; do
  [[ $(launch --gamemode --hud "$game") == "gamemoderun|mangohud|$game" ]]
done
[[ $(launch browser 'https://example.org/a?q=1&b=0') == 'chromium|--enable-gpu-rasterization|--enable-features=AcceleratedVideoDecodeLinuxGL|https://example.org/a?q=1&b=0' ]]
if launch browser --disable-sandbox 2>/dev/null; then exit 1; fi
if launch plan bogus 2>/dev/null; then exit 1; fi
for gpu in amd intel nvidia; do
  plan=$(launch plan "$gpu")
  [[ $plan == *lib32-vulkan-icd-loader* && $plan == *steam* ]]
done
echo 'OK · planos e argumentos do lançador. Nenhum pacote ou jogo foi executado.'
