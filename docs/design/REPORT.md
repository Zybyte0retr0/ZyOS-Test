# Relatório do Black Glass

Situação em 23/12/2026, na branch `feature/black-glass-design`. As Alphas 3 e 4 foram publicadas; a Alpha 5 está em preparação.

## Antes e depois

A Alpha 2 usava o Plasma com cores e papel de parede CEZBYTE, menu Kickoff e ícones Breeze. Agora há menu iniciar, Central de controle, Personalização, tema de ícones, sete papéis de parede e fonte próprios, e o login, o bloqueio e o instalador seguem a mesma identidade. Compare [antes](screenshots/00-antes-alpha2.webp) e [depois](screenshots/01-desktop.webp).

O gerenciador de janelas, a barra de tarefas, a bandeja, as notificações, o Dolphin, o Konsole e as Configurações continuam sendo os do KDE. Boot, PAM, rede, Chromium, ferramentas de desenvolvimento e sessões X11 e Wayland não mudaram.

## Situação por item

| Item | Situação | Evidência |
| --- | --- | --- |
| Menu, busca, fixar, energia, tecla Meta e setas | Testado | Laboratório Plasma 6.3.4, capturas 02 e 03 |
| Central: rede cabeada, brilho, Não perturbe, bloqueio | Testado | Sistema instalado em VM, captura 05 |
| Central: Wi-Fi, Bluetooth, volume, mídia, bateria | Implementado, não testado | As VMs não têm esses dispositivos |
| Personalização, alto contraste e perfis | Testado | Laboratório, captura 12 |
| Vidro com desfoque (Ultra) | Testado em vídeo por software | VM com OpenGL llvmpipe, captura 17 |
| Vidro em Arquivos, Personalização e Developer Center | Testado em vídeo por software | Capturas 22, 23 e 24, estilo `desktop/glass/` |
| Notificações, alternador, visão geral | Testado | Capturas 05, 10 e 18 |
| Login, bloqueio, encerramento, instalador escuro | Testado | Captura 19, laboratório e imagem extraída |
| Resoluções de 1280×800 a 3840×2160, escalas de 100 a 200% | Parcial | Uma combinação por resolução, capturas 13 a 16 |
| Múltiplos monitores e leitor de tela | Não testado | |
| Refração do vidro e cantos inferiores arredondados | Bloqueado | O KWin 6.3 com Breeze não oferece |
| Quadros por segundo, latência e GPU | Não testado | Exigem máquina física |

As capturas com `ultra` no nome vêm do sistema instalado em VM. As demais vêm do laboratório, que compõe por software e não mostra desfoque.

## Defeitos achados e corrigidos nos testes

- A verificação do build cortava nomes de módulo com sublinhado e reprovava a ISO.
- "Desligar" tinha ícone diferente dos vizinhos no login.
- A rede cabeada mostrava um escudo: em 16 px, o Breeze aponta esse nome para o ícone de VPN.
- O efeito de contraste do KWin estava desligado, então a barra e o menu não recebiam a fumaça prevista.
- O vidro fechava quando uma janela encostava na barra.
- O gerenciador de arquivos abria opaco e só virava vidro ao recuperar o foco.
- A primeira correção da altura da central não bastava: na primeira abertura ela ainda aparecia com rolagem. Agora os módulos carregam no início da sessão.
- A central ficava baixa e com rolagem quando o brilho respondia depois de ela abrir.

## Skills, agentes e decisões

As skills e suas origens estão em [SKILLS](SKILLS.md). Os agentes `zy-*` estão definidos no repositório, mas não foram acionados: o trabalho foi feito em uma única sessão. Decisões de design estão em [DESIGN_SYSTEM](DESIGN_SYSTEM.md), a situação inicial em [AUDIT](AUDIT.md) e as medições em [PERFORMANCE](PERFORMANCE.md).

## Matriz de avaliação

Autoavaliação. Os pontos perdidos correspondem ao que não foi testado ou não existe.

| Critério | Nota | Motivo do desconto |
| --- | --- | --- |
| Funcionalidade | 21 de 25 | Cinco módulos da central sem teste com hardware |
| Visual | 16 de 20 | Sem refração, cantos inferiores retos |
| Consistência | 12 de 15 | Ícones coloridos do Breeze em módulos das Configurações |
| Performance | 9 de 15 | Só memória e processador ocioso medidos, 79 MiB a mais após abrir os painéis |
| Usabilidade | 8 de 10 | Sem teste com usuários nem com vários monitores |
| Acessibilidade | 7 de 10 | Contraste, foco e teclado verificados, leitor de tela não |
| Identidade | 4 de 5 | Falta aplicá-la ao Chromium |
| **Total** | **77 de 100** | |

## Riscos e próximos passos

- Atualizações do Plasma podem mudar as interfaces privadas usadas pelo menu e pela central. O build e a rotina da ISO acusam módulo ausente ou erro de QML.
- Testar em máquina física: vídeo acelerado, Wi-Fi, som, bateria e dois monitores.
- Resolver a atualização do GRUB no sistema instalado antes de recomendar a instalação ([limites](../KNOWN-ISSUES.md)).
