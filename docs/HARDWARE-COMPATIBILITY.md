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

## Alpha 7 · coleta local nos dois notebooks

**PENDENTE EM HARDWARE FÍSICO.** O Samsung NP470R4E-KD1BR e o Dell Inspiron 3421 continuam sem medições reais. Execute no Zynsole como usuário comum em cada notebook. Os comandos criam uma pasta privada, coletam o estado inicial em JSON e mostram as verificações de vídeo e energia. Os arquivos de saída são criados com permissão 0600 e nunca sobrescritos.

```sh
pasta=$(mktemp -d "$HOME/zyos-teste.XXXXXXXX")
zyos doctor --report --output "$pasta/inicial.json"
zyos doctor --motion --video --graphics --power
printf '%s\n' "$pasta"
```

1. No teclado brasileiro, teste a tecla física adicional e as combinações para produzir `/`, `?`, `°`, `ç`, `Ç`, acentos e caracteres especiais em um documento vazio. Compare o mapa do Plasma ao de `zyos doctor --auth`. A leitura de pc105 com BR mostra o mapa configurado pelo instalador. Ela não confirma a tecla física. Preserve o layout de outros teclados.
2. Registre resolução, frequência e driver. Efetue uma reprodução em tomada, outra em bateria, e compare o mesmo tempo com o fundo estático. Teste o bloqueio, o retorno à sessão, o brilho e as teclas Fn. No sistema instalado, salve o trabalho, feche a tampa, confirme suspensão efetiva e confira se o wallpaper volta no estado correto após acordar.
3. Valide Wi-Fi, cabo, Bluetooth, fones, alto-falantes, microfone, USB, touchpad, HDMI e reconexão do monitor. Repita após a suspensão. Capture o estado final no mesmo terminal.

```sh
zyos doctor --report --output "$pasta/retorno.json"
zyos doctor --motion --video --power --performance --format text --output "$pasta/comparacao.txt"
```

O relatório padrão reúne os oito grupos originais. Os detalhes de Motion aparecem em sessão, os de vídeo em gráficos e os de energia em hardware. Nos relatórios exportados, somente a opção explícita `--network` acrescenta a consulta DNS a deb.debian.org. O botão Doctor + DNS continua invocando `zyos doctor` sem argumentos, com a consulta DNS original. Nenhum relatório é enviado automaticamente. Revise os arquivos antes de compartilhar. A ferramenta só inclui identificadores públicos de modelo e classe, contagens e medidas selecionadas. O modelo aparece como indisponível quando não pode ser identificado de forma segura. A leitura de Motion usa as preferências gravadas, sem abrir as mídias. O diagnóstico não testa senhas, não captura imagens da sessão e não coleta nomes de redes, títulos de arquivos ou números de série.

### Intel HD Graphics 4000 e reprodução

Para Ivy Bridge, confira o driver i915, o renderizador Mesa e a interface EGL ou GLX informada pelo KWin. A presença de uma biblioteca VA-API, de um backend Qt ou de um formato NV12 no FFmpeg não comprova decodificação acelerada. O Doctor diferencia perfis H.264 de decodificação VLD dos perfis de codificação. Se o perfil estiver ausente, compare `vainfo` e `LIBVA_DRIVER_NAME=i965 vainfo` dentro da sessão, sem alterar o ambiente global. Use H.264 8 bits 4:2:0 para a primeira comparação. HEVC, AV1, Vulkan moderno e AVX2 não são pré-requisitos.

Comece em 720p a 15 FPS. Só aumente para 24 ou 30 FPS e depois para 1080p se CPU, bateria e reprodução se mantiverem estáveis. Com uma janela de prévia visível, compare a carga do processo no Monitor do Sistema e a atividade do motor de vídeo com `intel_gpu_top`, quando a ferramenta e as permissões estiverem disponíveis. Compare com a prévia pausada. Este método não confirma sozinho transferência sem cópia. A memória gráfica integrada é compartilhada. A medida de RAM disponível é do sistema inteiro, e o RSS de processos pode contar páginas compartilhadas repetidamente.

No Dell com disco rotacional, rode `vmstat 1 31` antes e durante uma prévia de 30 segundos. Descarte a primeira linha de dados, que resume o tempo desde o boot. Compare leitura, escrita, espera por E/S e pressão PSI. Repita após fechar o editor para detectar atividade residual. Registre o brilho, a carga inicial e final, o tempo e o perfil de energia com cada resultado. A estimativa do firmware não mede autonomia real.

### Regressões de abertura investigadas

Os [dados brutos do Live](evidencias/alpha6/52178842432-response.md) mostram sobreposição dos intervalos centrais das dez reaberturas por versão. Quartis calculados pelo método inclusivo de `statistics.quantiles`.

| Aplicativo | Alpha 5, Q1–Q3 (ms) | Alpha 6, Q1–Q3 (ms) | Diferença das medianas (ms) |
|---|---:|---:|---:|
| Zynsole | 299,5–309,75 | 300–313,25 | +1 |
| ZyScript | 325–343,25 | 337,75–345,5 | +7 |
| Zyrchives | 383–403,75 | 393,75–410 | +10 |

As dez aberturas compartilham o mesmo boot em cada versão. A dispersão não permite atribuir a variação ao Baloo, KIO ou compositor. Os caches globais hicolor e Fontconfig já são preparados por `linux/configure`. Nenhum serviço, indexador ou efeito foi desativado. Use `zyos doctor --performance --session` para acompanhar RSS agregado de Baloo, KIO, Plasma e KWin, caches, PSI e falhas de unidades. Compare os registros no mesmo equipamento, sob a mesma carga. Para investigar a ordem de ativação, consulte localmente `systemd-analyze --user critical-chain` sem exportar a saída bruta.
