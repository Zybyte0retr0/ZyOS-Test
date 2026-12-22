# Jogos no ZyOS Core 0.4.2

## Jogue na própria VM

No Iniciar abra **Navegador** e clique em **Jogar**. O comando
`web zyos://jogo` também abre Circuito, o jogo local com nove fases. Clique
em uma das nove peças ou use as teclas de 1 a 9, da esquerda para a direita.
Cada jogada inverte uma cruz. Apague todas as luzes, pressione Enter para
avançar ou R para reiniciar a fase. Início retorna ao HTML local. O jogo
só redesenha após a entrada. Não há download, script remoto nem serviço residente.

O Core é um sistema independente. A VGA emulada oferece um framebuffer
1024 × 768 desenhado pela CPU. O cliente HTTP próprio ainda não tem TLS,
JavaScript, WebGL, WebGPU ou decodificação VA-API. O leitor PE de console
não implementa Win32 gráfico, DirectX, o ambiente de execução Linux ou Proton.
Por isso a ISO não executa clientes Steam, Epic, Heroic ou Lutris.

## Opção para o computador com Linux

O utilitário `optional/zyos-play` roda fora da VM, por escolha do usuário.
Não ativa serviços no boot, não altera a ISO e não compartilha o ZyFS. Os jogos
e a janela do navegador aparecem no sistema hospedeiro. Requer Bash e os
programas indicados no PATH. Exemplos a partir da pasta extraída do kit


```sh
bash optional/zyos-play status
bash optional/zyos-play plan amd
bash optional/zyos-play steam
bash optional/zyos-play --gamemode --hud lutris
bash optional/zyos-play heroic
bash optional/zyos-play browser https://webgpu.github.io/webgpu-samples/
```

- **Diagnóstico.** Confira o dispositivo exibido por `vulkaninfo --summary`
  e os perfis com `vainfo`. A mera presença das bibliotecas Vulkan x86-64 e
  i686 não prova que a GPU está acelerada. O desempenho depende da GPU, do
  driver e do próprio jogo.
- **Arch Linux x86-64 existente.** Escolha `amd`, `intel` ou `nvidia` no plano.
  Habilite [multilib](https://wiki.archlinux.org/title/Official_repositories#multilib)
  no hospedeiro se necessário. O comando explícito `bash optional/zyos-play install amd`
  solicita uma atualização completa do Arch e a instalação interativa dos
  pacotes pelo pacman. Troque o fabricante antes de executar. Revise a transação
  e a compatibilidade do equipamento. Não use em outra distribuição. Para NVIDIA,
  é necessário um driver de kernel compatível já configurado pelo administrador.
  Intel usa o driver de mídia moderno. GPUs antigas e híbridas podem exigir
  outros pacotes. O utilitário não edita repositórios, configurações do kernel
  ou políticas de segurança. Interrompe a instalação se a consulta local falhar.
- **Steam.** Ative a compatibilidade em Steam → Configurações → Compatibilidade
  e selecione a versão de Proton por jogo quando necessário. O próprio cliente
  administra os runtimes e a tradução gráfica DXVK/VKD3D. Para aplicar apenas
  ao jogo, use `gamemoderun mangohud %command%` nas opções de inicialização
  e abra a Steam sem as opções equivalentes do script.
- **Epic.** O Heroic abre a biblioteca da conta Epic. Com Flathub configurado,
  o comando opcional é `flatpak install --user flathub com.heroicgameslauncher.hgl`.
  Escolha um runtime Wine compatível no gerenciador do Heroic ou use Lutris.
  O Flatpak precisa das extensões apropriadas dentro da sandbox. Os controles
  do lançador não são aplicados ao Heroic em Flatpak.
- **Navegador.** Feche sessões existentes do Chromium antes de iniciar o perfil.
  O script solicita rasterização por GPU e decodificação acelerada no Chromium
  ou Chrome. Se só houver Firefox, usa as configurações nativas dele.
  Em `chrome://gpu` confira WebGPU, Vulkan, WebGL e Video Decode. No Firefox
  use `about:support`. VA-API auxilia a reprodução de vídeo. WebGPU e Vulkan
  continuam sujeitos à versão e à lista de compatibilidade do navegador.
  O script mantém a sandbox e as proteções de driver.

## Limites de compatibilidade

**League of Legends e VALORANT** exigem o Riot Vanguard com suporte do sistema
Windows. Não funcionam no Core nem por Wine ou Proton no Linux. Use o ambiente
oficial compatível da Riot. Nada aqui altera drivers ou tenta contornar o
anti-cheat. Outros jogos podem depender de antitrapaça ou DRM específicos.

Antes de comparar FPS, escolha no mesmo PC a mesma cena, resolução e driver.
Meça tempos de quadro e os 1% mais lentos com o MangoHud. Repita com e sem
GameMode. A 60 Hz o intervalo disponível é de 16,67 ms e a 120 Hz é de 8,33 ms.
A validação desta versão usou QEMU TCG, sem GPU 3D ou jogos comerciais.
Não há medição que sustente uma promessa de 60 ou 120 FPS.

Referências para conferir versões e requisitos

- [Proton da Valve](https://github.com/ValveSoftware/Proton)
- [Heroic](https://heroicgameslauncher.com/) e [Lutris](https://lutris.net/)
- [Vulkan no Arch](https://wiki.archlinux.org/title/Vulkan)
- [MangoHud](https://github.com/flightlessmango/MangoHud) e [GameMode](https://github.com/FeralInteractive/gamemode)
