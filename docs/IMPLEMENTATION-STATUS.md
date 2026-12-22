# ZyOS Linux · 1.0.0-alpha.1

Ponto de partida 4ad4635 preservado em legacy-core-0.4.3 e legacy/zyos-core-0.4.x. Desenvolvimento em next/linux. O boot e o instalador exigem validação independente dos testes do Core.

Primeira integração em curso. Debian 13, raiz Docker isolada, live-boot, SDDM, Plasma, Qt, Chromium, Calamares, GRUB. Execute make doctor, make iso e make test. Acompanhe os registros e capturas em out/next. Testes em hardware e de instalação completa pendentes.

A revisão 4933764 passou pelos testes Qt no contêiner. A proteção de privacidade interrompeu o build na existência de /root/.ssh. Foi confirmado um diretório vazio. A correção usa rmdir, que falha se houver qualquer arquivo. O modo de instalação usa somente o binário absoluto do Calamares. A imagem local está sendo comprimida após inspeção do initramfs.
