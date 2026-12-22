# ZyOS Desktop · CEZBYTE

O Plasma 6 cuida do painel inferior, Kickoff, tarefas por ícone, bandeja, calendário e notificações. Meta abre o lançador, Alt+Espaço abre o KRunner, Alt+Tab alterna janelas e Meta+setas encaixa a janela ativa. Use o menu de contexto do Dolphin para abrir um terminal na pasta. Consulte os atalhos ativos nas Configurações do Sistema quando o perfil tiver sido personalizado.

O KWin administra os dispositivos de vídeo via DRM/KMS na sessão Wayland. Não há modo fixado no perfil. Na Central de controle abra **Monitores e escala** para selecionar os modos anunciados por cada dispositivo, escala, rotação e disposição. A entrada passa pelo libinput. Em **Mouse** ou **Touchpad**, ajuste perfis, velocidade, rolagem e gestos conforme os recursos oferecidos. O layout pode ser alterado em **Teclado**. Nenhum ajuste tenta forçar uma frequência acima da anunciada.

## Identidade e acessibilidade

Os esquemas KDE em `desktop/overlay/usr/share/color-schemes` definem as cores. As cores de seleção definem o foco. As cores de texto sobre seleção são específicas para cada esquema.

| Token | Noite | Dia |
|---|---|---|
| Base | #090B0F | #FFFFFF |
| Janela | #101319 | #EDF1F8 |
| Conteúdo | #171B23 | #FFFFFF |
| Botão | #202631 | #DFE7F5 |
| Texto | #F5F7FA | #101319 |
| Texto secundário | #A0A8B8 | #44536A |
| Acento | #4F8CFF | #2157BE |
| Sucesso | #35C98B | #166B46 |
| Atenção | #E6B450 | #88450D |
| Erro | #EF6464 | #AF2632 |

Noto Sans 10 pt para texto e JetBrains Mono 10 pt para código. Na Central de controle, a grade usa 10 px lógicos entre ações, 16 px entre grupos, cantos de 8 px, foco de 2 px e altura de linha acrescida de 26 px nos botões. Superfícies opacas sem desfoque, um plano de elevação nos botões e sem sombra adicional. O estado pressionado usa o tom intermediário da paleta. Estados desabilitados seguem o Breeze. As janelas próprias têm rolagem e mudam para uma coluna em telas estreitas. Tab move o foco e Espaço aciona um botão. O fator de duração inicial do Plasma é 0,65, com curvas nativas do compositor. Ajuste ou reduza em **Movimento**. Não foram medidos FPS ou latência.

## Sessão e inicialização

A entrada de autostart aplica uma única vez o esquema Noite e o papel vetorial Horizonte se a conta recebeu o marcador em `/etc/skel/.config/zyos`. Não modifica perfis antigos. A janela de boas-vindas abre na primeira sessão instalada e permanece acessível pelo menu. Se a API do Plasma ainda estiver indisponível durante o login, use os atalhos **Noite** e **Papel de parede ZyOS** na Central. Os botões abrem os módulos reais do sistema no contexto do usuário.

O SDDM reutiliza os controles de autenticação Breeze com o fundo Horizonte. O Plymouth utiliza texto centralizado e assinatura CEZBYTE tipográfica. Não há PNG oficial no histórico Git consultado. Para incluir a marca oficial, copie `assets/cezbyte-logo.png` para `/usr/share/plymouth/themes/zyos/cezbyte-logo.png` na imagem antes de executar `desktop/activate.sh` no chroot. A opção preserva proporções e não acrescenta pausa ao boot. Regenere o initramfs após ativar.

## Evidências e limites

Execute `python3 desktop/test.py` com PySide6. Em ambiente local Qt offscreen, as duas janelas abriram, as ações foram encaminhadas para o despachante de teste, o marcador foi consumido uma só vez e o contraste nominal mínimo para texto normal em cinco grupos foi 6,12:1 em Noite e 6,62:1 em Dia. A seleção do tema retornou zyos em cópia isolada do Plymouth Debian. O SVG foi rasterizado com Inkscape. Essas verificações não validam renderização do initramfs, autenticação do SDDM, execução de cada módulo, cursor em hardware, HiDPI, múltiplos monitores ou taxa de quadros.
