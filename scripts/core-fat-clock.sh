# Carregar no job Ubuntu antes de gerar o volume FAT.
# O mtools do Ubuntu 24.04 pode usar a hora atual mesmo com SOURCE_DATE_EPOCH.
# Limitar o relógio fixo aos três utilitários, sem afetar make, GCC ou QEMU.
mkdir -p "$RUNNER_TEMP/zyos-fat"
for name in mformat mmd mcopy; do
    binary=$(command -v "$name")
    printf '%s\n' '#!/bin/sh' "exec faketime '2024-01-01 00:00:00' \"$binary\" \"\$@\"" > "$RUNNER_TEMP/zyos-fat/$name"
    chmod +x "$RUNNER_TEMP/zyos-fat/$name"
done
export PATH="$RUNNER_TEMP/zyos-fat:$PATH"
