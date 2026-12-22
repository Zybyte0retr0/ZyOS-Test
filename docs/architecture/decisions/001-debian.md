# ADR 001 · Debian 13 amd64

Escolhemos Debian stable por manutenção previsível, APT assinado, KDE 6 e integração Debian do Calamares. Fedora e Arch exigiriam acompanhar ciclos de mudança mais rápidos. Ubuntu LTS mudaria o empacotamento do Chromium. Backports ficam para equipamentos com incompatibilidade documentada.

O ambiente local bloqueou mount mesmo com namespace de usuário. Em vez de exigir live-build privilegiado, a compilação instala pacotes oficiais em um contêiner Debian descartável, exporta o sistema de arquivos com os proprietários do contêiner e usa sqfstar. O kernel, live-boot, live-config, systemd e OverlayFS funcionam fora do Docker. O contêiner não é necessário no computador de destino. A imagem de base e os repositórios móveis permitem correções de segurança. Registre versões e hash por build. Não se presume reprodutibilidade bit a bit.
