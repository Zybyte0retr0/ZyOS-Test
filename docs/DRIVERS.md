# Drivers

O Linux da distribuição fornece DRM/KMS, USB HID, ACPI, NVMe, AHCI e módulos de rede. Os pacotes de firmware escolhidos vêm do componente Debian non-free-firmware. Confira o manifesto. Não inclua drivers de terceiros sem revisar a licença.

Use zyos hardware, zyos drivers, lspci -nnk, lsusb, kscreen-doctor -o e journalctl -b -k para identificar GPU, driver, modos e mensagens de firmware. Compare glxinfo -B, vulkaninfo --summary e vainfo com chrome://gpu. Em GPU híbrida consulte switcherooctl list antes de usar switcherooctl launch. Não force aceleração no Chromium. CUDA, ROCm e instalação automática do driver proprietário NVIDIA não estão validados.

## Intel e VA-API

A imagem declara `i965-va-driver` para as HD Graphics antigas, incluindo a HD 4000, e `intel-media-va-driver` para Intel Gen8 ou mais recente. O kernel seleciona o módulo DRM e a libva escolhe o backend. Não fixe `LIBVA_DRIVER_NAME` globalmente. O driver VA-API é independente do driver OpenGL do Mesa. Um perfil de decodificação anunciado em `vainfo` ainda requer teste de reprodução do codec e verificação de uso da GPU.

## Perfis de energia

O build do ZyOS usa `--no-install-recommends`. Por isso, a lista de pacotes inclui explicitamente `power-profiles-daemon`, recomendado pelo PowerDevil no Debian 13. O Plasma e o comando `zyos-power` compartilham o serviço do sistema e a autorização do Polkit. Não há um segundo daemon do ZyOS nem um script que reaplique o perfil a cada login.

| Comando | Efeito |
|---|---|
| `zyos-power list` | Lista os perfis anunciados. O asterisco marca o ativo. |
| `zyos-power economy` | Seleciona `power-saver` para priorizar autonomia. |
| `zyos-power balanced` | Volta ao perfil equilibrado padrão do serviço. |
| `zyos-power performance` | Solicita desempenho apenas quando o serviço oferece o perfil. |

Use a sessão local. A ferramenta recusa a troca quando detecta outro gerenciador ativo ou não consegue verificar o estado dos serviços. O código de saída é 0 para sucesso, 1 para falha na consulta ou alteração e 2 para argumentos incorretos. A presença de um perfil não comprova ganho de desempenho. O firmware pode limitar a potência por temperatura ou alimentação. O comando não altera brilho, políticas de tampa, proteções térmicas ou aparência.

O PowerDevil continua responsável pelas ações de energia da sessão. Durante a instalação, a mídia Live preserva a inibição já configurada da suspensão automática por inatividade em alimentação externa e bateria. Não teste suspensão durante a cópia do sistema.
