# Inicialização da Alpha 6

O caminho Live passa por GRUB híbrido, kernel, initramfs com live-boot e SquashFS, systemd, SDDM e Plasma. No instalado há um sistema de arquivos gravável, GRUB da plataforma e autenticação obrigatória. Um tempo Live não representa o segundo caminho.

O teste em tests/next/boot.py mede o tempo monotônico desde a partida do QEMU. O primeiro quadro válido do Plymouth, ZYOS_SESSION (autostart do Plasma) e ZYOS_INPUT_OK (clique e tecla aceitos no terminal) são marcos distintos. A sondagem varia de 250 ms a 1 s após o splash. ZYOS_PASS inclui compilação, navegador e verificações. O perfil Review de USB UEFI leva tempo extra para capturas e benchmarks.

No artefato, PERFORMANCE-REPORT.md recebe os registros de systemd-analyze time, blame e critical-chain, processos por RSS, amostra de vmstat, pressão e estatísticas de disco, limitados à VM. Serviços que iniciam em paralelo não têm tempos somáveis. Para o instalado, recolha os mesmos indicadores a frio e a quente antes de alterar o sistema. Use também `zyos doctor --boot --report` e `systemctl --failed`.

A construção atualiza globalmente os caches de fontes e ícones após aplicar os arquivos do ZyOS. Evita trabalho redundante no primeiro acesso. O initramfs mantém cobertura de hardware e compressão zstd. Foram preservados a detecção de outros sistemas, as esperas necessárias de disco e o acesso à recuperação. A redução do tempo total precisa ser confirmada em ensaios pareados.
