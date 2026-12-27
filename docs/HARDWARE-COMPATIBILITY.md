# Matriz de compatibilidade

O primeiro alvo de teste é x86-64 com dois núcleos, 4 GiB, VGA VirtIO e 32 GiB descartáveis para instalação. Não são mínimos aferidos. A matriz física está integralmente pendente.

| Grupo | Verificação pendente em equipamento real |
|---|---|
| Intel | i915 ou xe, Vulkan ANV, VA-API e retomada |
| AMD | amdgpu, Radeon, RADV, suspensão e troca de GPU |
| NVIDIA | Nouveau, gráficos híbridos, MOK e driver recomendado pelo fabricante |
| Tela | EDID, hotplug, escalas, rotação e 60 a 165 Hz em modos anunciados |
| Resoluções | 1280×720, 1366×768, 1600×900, 1920×1080, 1920×1200, 2560×1440, 2560×1080, 3440×1440, 3840×2160 |
| Entrada | ABNT2, botões extras, touchpad, gestos, palma, cursor sob carga |
| Conectividade | DHCP, IPv6, DNS, VPN, Wi-Fi, WPA3, reconexão, Bluetooth |
| Multimídia | PipeWire, microfone, HDMI, DisplayPort, WebRTC, captura e codecs |
| Disco e boot | SATA, NVMe, USB 2/3, dual boot, criptografia, Rufus, Ventoy, Secure Boot |
| Energia | ACPI, bateria, calor, hibernação e suspensão |

Anote fabricante, modelo, PCI IDs, firmware, kernel, configuração e resultado por dispositivo. Uma linha só passa após teste reproduzível. Em caso de falha gráfica selecione Gráficos seguros.

## Alpha 6 em Ivy Bridge

| Referência informada | Recursos esperados | Estado |
|---|---|---|
| Samsung NP470R4E-KD1BR, i5-3230M, 8 GB | HD 4000, i915, AVX, sem AVX2 | Não testado fisicamente |
| Dell Inspiron 3421, i5-3337U, 16 GB, HD de 320 GB | HD 4000, i915, AVX, sem AVX2, FMA ou BMI2 | Não testado fisicamente |

Execute na sessão gráfica, sem sudo, após cada boot normal e novamente após a retomada no sistema instalado.

```sh
zyos doctor --hardware --graphics --network
zyos doctor --hardware --graphics --network --report --output diagnostico-inicial.json
zyos-power list
```

- **CPU e energia.** O Doctor mostra a interseção das instruções anunciadas pelos processadores lógicos. A ausência de AVX2 é esperada nesses modelos. O teste sintético cobre a leitura de flags, sem atestar todos os binários de terceiros. Antes de publicar uma imagem, teste os aplicativos e a compilação nos dois processadores. Registre a carga na bateria e na tomada, autonomia quando o dispositivo a informar, temperaturas, teclas Fn e resposta do brilho. Após a instalação, feche a tampa, confirme a suspensão e valide monitor, bloqueio, áudio e rede no retorno.
- **Gráficos.** Confira o DRM, a interface do compositor e os renderizadores do KWin e do GLX separadamente. Em Wayland, um cliente GLX pode usar XWayland. O Doctor sinaliza renderizadores de software conhecidos e mantém a aceleração inconclusiva quando faltam dados. Verifique o modo gráfico seguro em teste separado. Compare reprodução de vídeo, conexão HDMI e fluidez com a mesma resolução e os efeitos Black Glass ativos.
- **Rede e som.** A consulta do Doctor à resolução de `deb.debian.org` usa o resolvedor do sistema quando existe rota padrão. Cache e arquivos locais podem atender à consulta. Teste também reconexão após desligar o Wi-Fi e desconectar o cabo, pareamento Bluetooth, gravação de microfone e reprodução em fones e HDMI. A contagem de entradas exclui monitores de saída.

## Evidência de desenvolvimento

A simulação local do APT com o índice amd64 do Debian 13 resolveu os dois drivers VA-API Intel e o serviço de perfis sem remoções. O teste `python3 -B -m unittest apps.tests.test_devices` usa arquivos e respostas simulados para verificar sinais de hardware, ausência de recursos, privacidade do relatório, seleção de perfis e recusa de conflitos. Esses resultados não medem autonomia, aceleração ou desempenho nos notebooks.

## Alpha 6 em equipamento virtual

Calamares, GRUB, Plasma Wayland, SDDM, desbloqueio e rede foram [testados com SeaBIOS e OVMF](TEST-REPORT.md) em QEMU/KVM, Q35, 2 vCPUs e 4 GiB. O armazenamento usado pelo sistema instalado foi VirtIO com um disco descartável por firmware. Os tempos de boot, a resposta gráfica e a reprodução do vídeo não estabelecem requisitos mínimos ou desempenho de hardware físico. A [verificação do mapeamento brasileiro](AUTHENTICATION.md) ainda requer a prova de digitação em teclado ABNT2 real.
