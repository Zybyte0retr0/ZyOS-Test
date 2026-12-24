> Histórico do Core 0.4.x. Para Linux, veja [build](docs/BUILD.md) e [continuidade](docs/IMPLEMENTATION-STATUS.md).

# Compilar e usar o ZyOS 0.4.3

## Ambiente

Use x86-64. Esta entrega veio de Debian com GCC 14.2, binutils 2.44, Make 4.4.1, NASM 2.16.03, Inkscape 1.4, mtools 4.0.48, xorriso 1.5.6, Python 3.12.14, Pillow 13 e QEMU 10.0.13. Confira as [versões e assinaturas de firmware](docs/evidencias/0.4.2/setup.txt). A mesma versão de fontes pode gerar binários diferentes com outras ferramentas. A época dos metadados da mídia é fixa. As ferramentas do hospedeiro não fazem parte do Core.

Em Debian ou Ubuntu 24.04, instale as dependências disponíveis para a sua distribuição. Em WSL2 (roteiro preparado), use a distribuição x86-64 e trabalhe no sistema de arquivos do WSL. Para abrir janelas use WSLg, ou abra o kit com QEMU no Windows.

```sh
sudo apt-get update
sudo apt-get install git build-essential binutils nasm inkscape mtools xorriso python3 python3-pil python3-venv qemu-system-x86 qemu-system-gui ovmf seabios
git clone -b main https://github.com/Zybyte0retr0/ZyOS-Test.git
cd ZyOS-Test
make setup
make -j2
make iso
make inspect
(cd dist && sha256sum -c SHA256SUMS.txt)
make run
# Após encerrar o BIOS com F10 e Enter
make run-uefi
```

O arquivo gerado é `dist/ZyOS-Core-0.4.3-x86_64.iso`. Para reproduzir a revisão nativa anterior (0.4.2), faça outro clone e execute `git switch --detach 01dbcd55e13e3a9fe40684cc32e28168d06b2840` antes de compilar. Use `30303ff` e `make -C zyos-core` para a 0.4.1 recuperada.

O alvo setup verifica o ambiente sem instalar pacotes. As VMs usam o arquivo `dados/zyos.img` e não precisam de rede. Se faltar OVMF, confira os dois arquivos `OVMF_{CODE,VARS}_4M.fd` em /usr/share/OVMF. Para outro prefixo use SYS e PATH conforme a instalação. Se mtools acusar disco cheio, confira o tamanho de BOOTX64.EFI e a regra de setores no Makefile. Não substitua um volume pessoal. Faça backup com a VM desligada. `make clean` só apaga saídas conhecidas.

## Testes e HTML

```sh
make test-core
make web
python3 web/build.py --check
cmp ZyOS.html dist/pages/index.html
python3 -m venv /tmp/zyos-web
. /tmp/zyos-web/bin/activate
pip install playwright==1.56.0
python -m playwright install chromium
make test-web
```

O alvo conjunto é `make test`. O alvo `make kit` inclui validação nativa, ISO e um disco de dados de exemplo. Não é necessário Node.js, servidor, Python ou rede para abrir o HTML entregue. Para hospedagem estática publique o conteúdo de dist/pages. Confira o [roteiro de validação Web](docs/VALIDACAO-WEB.md).

## Primeiro uso no Windows

Roteiro preparado para Windows, com boot validado em QEMU no ambiente de compilação. Baixe o [kit](https://github.com/Zybyte0retr0/ZyOS-Test/releases/download/v0.4.3/ZyOS-Core-0.4.3-QEMU.zip) e [somas](https://github.com/Zybyte0retr0/ZyOS-Test/releases/download/v0.4.3/SHA256SUMS.txt). Compare a linha do ZIP com `Get-FileHash .\ZyOS-Core-0.4.3-QEMU.zip -Algorithm SHA256`. Instale QEMU x86-64 com o executável no PATH. Extraia em pasta nova e execute `iniciar.cmd`. O script cria uma VM PC com VGA padrão e 64 MiB, monta a ISO no CD e conecta o arquivo .img como IDE primário. Salve em Notas, desligue por F10 e Enter e abra novamente a mesma pasta. Não extraia por cima de seus dados. A ISO sozinha inicia em modo temporário.

VirtualBox não validado. Para uma tentativa sem persistência, crie uma VM Other 64-bit, VGA compatível, 64 MiB ou mais, sem rede, com ISO na unidade óptica e boot pelo CD. Mantenha EFI desligado no primeiro teste. O driver ZyFS exige a identificação de disco do QEMU. Secure Boot e instalação em máquina física não fazem parte deste teste.

## ISO híbrida

Em 0.4.2 o catálogo El Torito tinha duas entradas, mas os primeiros 512 bytes estavam vazios. Não havia MBR, GPT ou partição EFI acessível como disco. Na 0.4.3 o MBR próprio carrega quatro setores de 512 bytes via INT 13h estendida e informa ao carregador BIOS que a unidade usa setores de disco. No CD, El Torito continua sem emulação e lê blocos de 2048 bytes.

A única partição MBR ativa é a ESP FAT12 de tipo 0xEF. Não há GPT concorrente. O catálogo UEFI e a partição apontam para os mesmos 544 setores. A entrada ISO 9660 de `/EFI/BOOT/BOOTX64.EFI` referencia os mesmos bytes contíguos do FAT. O empacotamento recusa desalinhamento. A imagem de 402 KiB não alcançou sequer o MBR no SeaBIOS, que calculou zero cilindros. A ESP maior completa 1008 setores (16 × 63), o mínimo observado para essa geometria. A ISO continua dentro do limite de 518 KiB.

**Rufus**. Confira o hash da Release, faça backup e confirme a unidade de destino. A gravação apaga todos os dados do pendrive. Selecione a ISO e prefira **Imagem DD** para BIOS e UEFI. Se oferecido, o modo **Imagem ISO** com FAT32 só cobre UEFI x86-64, pois a extração não preserva o MBR. Secure Boot não é suportado. Use uma VM para testar. Nem Rufus no Windows, nem Etcher ou hardware real foram validados. Iniciar via firmware USB não adiciona drivers USB de teclado, mouse ou armazenamento ao kernel.

Após `make iso`, valide sem gravar em mídia física.

```sh
iso=dist/ZyOS-Core-0.4.3-x86_64.iso
file "$iso"
xorriso -indev "$iso" -report_el_torito plain -report_system_area plain
make test-package
python3 tests/hybrid.py --firmware BIOS --iso "$iso"
python3 tests/hybrid.py --firmware UEFI --iso "$iso"
(cd zyos-core && python3 tools/measure.py --compare ../distribuicao/0.4.2/*.iso && python3 tools/measure.py)
```

A [regra de publicação](docs/PUBLICACAO.md) vale para toda nova entrega. Use uma versão inédita e confira os anexos após o push na main.
