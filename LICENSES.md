# Autoria e dependências

ZyOS, CEZBYTE e autoria de Zybyte_retr0. O proprietário ainda não escolheu licença para seu código e arte. Não há concessão de licença de código aberto nesta revisão. MIT e GPL-3.0 são opções para avaliação futura.

O Core distribui os carregadores próprios, o kernel, as fontes bitmap geradas pelo projeto, o átomo, os ícones e a arte local. O Web incorpora os SVGs de zyos-core/assets, a ilustração Horizonte e as cores próprias. Usa fontes locais do navegador. Não incorpora bibliotecas de terceiros, fontes remotas nem firmware do QEMU. O [inventário de ferramentas](docs/evidencias/0.4.2/setup.txt) registra dependências externas de build e teste, que permanecem sob suas respectivas licenças. Playwright é distribuído separadamente sob Apache-2.0, QEMU sob GPL-2.0 e componentes com licenças próprias, e OVMF integra EDK II sob BSD-2-Clause-Patent e licenças de componentes.

Os avisos históricos da Alpha dizem respeito a outras imagens, não incluídas no Core ou no Web.

## Bundled third-party files
| File | License |
|---|---|
| `archiso/airootfs/usr/share/fonts/zyos/Orbitron.ttf` | SIL Open Font License 1.1 (`OFL-Orbitron.txt`) |
| `archiso/airootfs/usr/share/fonts/zyos/ShareTechMono-Regular.ttf` | SIL Open Font License 1.1 (`OFL-ShareTechMono.txt`) |
| `archiso/pacman.conf`, `pacman-init.service`, `etc-pacman.d-gnupg.mount` | adapted from archiso releng (GPL-3.0-or-later) |
