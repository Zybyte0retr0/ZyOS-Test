# Drivers

O Linux da distribuição fornece DRM/KMS, USB HID, ACPI, NVMe, AHCI e módulos de rede. Os pacotes de firmware escolhidos vêm do componente Debian non-free-firmware. Confira o manifesto. Não inclua drivers de terceiros sem revisar a licença.

Use zyos hardware, zyos drivers, lspci -nnk, lsusb, kscreen-doctor -o e journalctl -b -k para identificar GPU, driver, modos e mensagens de firmware. Compare glxinfo -B, vulkaninfo --summary e vainfo com chrome://gpu. Em GPU híbrida consulte switcherooctl list antes de usar switcherooctl launch. Não force aceleração no Chromium. CUDA, ROCm e instalação automática do driver proprietário NVIDIA não estão validados.
