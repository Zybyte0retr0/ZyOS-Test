# Compilar e usar o ZyOS 0.4.2

## Ambiente

Use x86-64. Esta entrega veio de Debian com GCC 14.2, binutils 2.44, Make 4.4.1, NASM 2.16.03, Inkscape 1.4, mtools 4.0.48, xorriso 1.5.6, Python 3.12.14, Pillow 13 e QEMU 10.0.13. Confira as [versões e assinaturas de firmware](docs/evidencias/0.4.2/setup.txt). A mesma versão de fontes pode gerar binários diferentes com outras ferramentas. A época dos metadados da mídia é fixa. As ferramentas do hospedeiro não fazem parte do Core.

Em Debian ou Ubuntu 24.04, instale as dependências disponíveis para a sua distribuição. Em WSL2 (roteiro preparado), use a distribuição x86-64 e trabalhe no sistema de arquivos do WSL. Para abrir janelas use WSLg, ou abra o kit com QEMU no Windows.

```sh
sudo apt-get update
sudo apt-get install git build-essential binutils nasm inkscape mtools xorriso python3 python3-pil python3-venv qemu-system-x86 qemu-system-gui ovmf seabios
git clone -b engenharia/zyos-core-web-042 https://github.com/Zybyte0retr0/ZyOS-Test.git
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

O arquivo gerado é `dist/ZyOS-Core-0.4.2-x86_64.iso`. Para reproduzir exatamente a revisão nativa, faça outro clone e execute `git switch --detach 01dbcd55e13e3a9fe40684cc32e28168d06b2840` antes de compilar. Use `30303ff` e `make -C zyos-core` para a 0.4.1 recuperada.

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

Roteiro preparado para Windows, com boot validado em QEMU no ambiente de compilação. Baixe o [kit](distribuicao/0.4.2/ZyOS-Core-0.4.2-QEMU.zip) e [somas](distribuicao/0.4.2/SHA256SUMS.txt). Compare a linha do ZIP com `Get-FileHash .\ZyOS-Core-0.4.2-QEMU.zip -Algorithm SHA256`. Instale QEMU x86-64 com o executável no PATH. Extraia em pasta nova e execute `iniciar.cmd`. O script cria uma VM PC com VGA padrão e 64 MiB, monta a ISO no CD e conecta o arquivo .img como IDE primário. Salve em Notas, desligue por F10 e Enter e abra novamente a mesma pasta. Não extraia por cima de seus dados. A ISO sozinha inicia em modo temporário.

VirtualBox não validado. Para uma tentativa sem persistência, crie uma VM Other 64-bit, VGA compatível, 64 MiB ou mais, sem rede, com ISO na unidade óptica e boot pelo CD. Mantenha EFI desligado no primeiro teste. O driver ZyFS exige a identificação de disco do QEMU. Secure Boot e instalação em máquina física não fazem parte deste teste.
