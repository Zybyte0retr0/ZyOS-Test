# ZyOS Desktop · CEZBYTE

Cores, materiais, componentes e perfis estão no [CEZBYTE Black Glass Design System](design/DESIGN_SYSTEM.md). Este arquivo trata do uso e dos limites.

O Plasma 6 cuida do painel inferior, tarefas por ícone, bandeja, calendário e notificações. O menu iniciar e a Central de controle são plasmoides do ZyOS sobre os modelos nativos. Meta abre o lançador, Alt+Espaço abre o KRunner, Alt+Tab alterna janelas e Meta+setas encaixa a janela ativa. Use o menu de contexto do Dolphin para abrir um terminal na pasta. Consulte os atalhos ativos nas Configurações do Sistema quando o perfil tiver sido personalizado.

O KWin administra os dispositivos de vídeo via DRM/KMS na sessão Wayland. Não há modo fixado no perfil. Em Ajustes do ZyOS abra **Monitores e escala** para selecionar os modos anunciados por cada dispositivo, escala, rotação e disposição. A entrada passa pelo libinput. Em **Mouse** ou **Touchpad**, ajuste perfis, velocidade, rolagem e gestos conforme os recursos oferecidos. O layout pode ser alterado em **Teclado**. Nenhum ajuste tenta forçar uma frequência acima da anunciada.

## Identidade e acessibilidade

O tema padrão dos perfis novos é **CEZBYTE**. A fonte única é `desktop/theme/tokens.json`. `make theme` regenera o esquema KDE, o tema do Plasma, o perfil do Konsole e `zyos/style.json`. `make theme-check` acusa divergência e roda também em `desktop/test.py`. Não edite os arquivos gerados. Os papéis de parede vêm de `desktop/theme/wallpapers.py`; o CEZBYTE original, de `CEZBYTE.svg` e `wallpaper.py`.

`zyos-visual` lê o renderizador informado pelo KWin a cada login. Em renderização por software, resultado indeterminado ou gráficos seguros, desliga desfoque e animações e usa superfícies opacas. `zyos-visual --status` mostra a decisão e `--mode auto|ultra|balanceado|performance` fixa a escolha. A tela **Personalização** faz o mesmo sem terminal. Valores alterados pelo usuário não são regravados.

Para voltar ao tema anterior, use **Noite** ou **Dia** em Ajustes do ZyOS, que trocam as cores, ou `plasma-apply-lookandfeel -a org.kde.breezedark.desktop` para o tema global. Painel e menus mantêm o tema Plasma CEZBYTE ao trocar só as cores.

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

Inter 10 pt para texto, Noto Sans para outros alfabetos e JetBrains Mono 10 pt para código. Em Ajustes do ZyOS, a grade usa 10 px lógicos entre ações, 16 px entre grupos, cantos de 8 px, foco de 2 px e altura de linha acrescida de 26 px nos botões. Superfícies opacas sem desfoque, um plano de elevação nos botões e sem sombra adicional. O estado pressionado usa o tom intermediário da paleta. Estados desabilitados seguem o Breeze. As janelas próprias têm rolagem e mudam para uma coluna em telas estreitas. Tab move o foco e Espaço aciona um botão. O fator de duração inicial do Plasma é 1, com curvas nativas do compositor. Ajuste ou reduza em **Movimento**. Não foram medidos FPS ou latência.

## Sessão e inicialização

A entrada de autostart aplica uma única vez o esquema CEZBYTE e o papel de parede Black Glass se a conta recebeu o marcador em `/etc/skel/.config/zyos`. Não modifica perfis antigos. A janela de boas-vindas abre na primeira sessão instalada e permanece acessível pelo menu. Se a API do Plasma ainda estiver indisponível durante o login, use **CEZBYTE** em Ajustes do ZyOS e escolha o fundo em **Personalização**. Os botões abrem os módulos reais do sistema no contexto do usuário.

O SDDM reutiliza os controles de autenticação Breeze com o fundo Black Glass e as cores do tema. O Plymouth utiliza texto centralizado e assinatura CEZBYTE tipográfica. A logo oficial, fornecida pelo proprietário, está em `assets/cezbyte-logo-original.webp`. `assets/prepare-logo.py` recorta o fundo preto e gera `assets/cezbyte-logo.png`, exibida no boot acima de ZyOS, e os ícones `zyos` usados no menu, na Central, no instalador e em Sobre o Sistema. Sem o PNG, o boot mantém só a assinatura tipográfica. Regenere o initramfs após ativar.

## Evidências e limites

Execute `python3 desktop/test.py` com PySide6. Em ambiente local Qt offscreen, as duas janelas abriram, as ações foram encaminhadas para o despachante de teste, o marcador foi consumido uma só vez e o contraste nominal mínimo para texto normal em cinco grupos foi 6,12:1 em Noite e 6,62:1 em Dia. A seleção do tema retornou zyos em cópia isolada do Plymouth Debian. O SVG foi rasterizado com Inkscape. Essas verificações não validam renderização do initramfs, autenticação do SDDM, execução de cada módulo, cursor em hardware, HiDPI, múltiplos monitores ou taxa de quadros.

Em sessão Plasma 6.3.4 (Ubuntu 25.04, 1280×800, composição por software) foram vistos painel, menu, busca, Dolphin e Konsole encaixados, Sobre o Sistema e Central. A troca para Noite permaneceu após reabrir o perfil, com um só painel e favoritos sem repetição. O desfoque com GPU, 1920×1080 e escala de 125% não foram verificados.
