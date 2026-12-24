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
