# CEZBYTE Black Glass Design System

Fonte única: `desktop/theme/tokens.json`. Depois de alterar, rode `python3 desktop/theme/generate.py`. O build recusa arquivo gerado fora de dia.

## Cor

| Papel | Token | Valor |
|---|---|---|
| Absoluto | `black` | `#000000` |
| Fundo | `base` | `#08090B` |
| Superfície | `window` | `#101216` |
| Elevado | `glass` | `#191C21` |
| Controle | `raised` | `#252932` |
| Texto | `text`, `textSecondary` | `#F5F5F7`, `#A1A1AA` |
| Ativo | `accent`, `accentSoft` | `#FFD400`, `#FFE36E` |
| Crítico | `danger` | `#E63946` |

Proporção aproximada: 80% preto e grafite, 15% texto e bordas, 5% amarelo. Amarelo significa ativo, selecionado, em foco ou ação principal. Vermelho significa erro, estado crítico ou destruição; em papel de parede aparece só como acento.

## Materiais

| Material | Onde | Como é feito |
|---|---|---|
| Zy Solid | Dolphin, editores, documentos, terminal (94%) | Esquema de cores, sem desfoque obrigatório |
| Zy Mica | Títulos, molduras, navegação lateral | Superfície opaca em tom próprio |
| Zy Acrylic | Diálogos, notificações, menus (90%) | SVG do tema com 84% e desfoque |
| Zy Liquid Glass | Barra, menu iniciar, central | SVG com 78%, brilho no topo, borda clara, desfoque e contraste do KWin |

O vidro é fumê: o KWin escurece o fundo e o desfoca. Isso permite de 62% a 66% de opacidade com texto a pelo menos 4,5:1. O contraste precisa estar ligado em `kwinrc`, porque o KWin não o carrega por padrão. Não há refração. Sem desfoque, o Plasma troca sozinho para os SVGs opacos.

Nas janelas, a transparência fica em `Colors:Header` do esquema de cores (65%). A decoração do Breeze a usa na barra de título. O estilo `ZyOS` (`desktop/glass/`), que é o Breeze com um fundo diferente, a estende às ferramentas e à lateral dos aplicativos listados no código. Listas e documentos continuam opacos. Sem desfoque, sem contraste ou com um esquema sem transparência, a janela é pintada opaca.

## Forma e espaço

Raios: controle 8, cartão 12, janela suspensa 16, barra 18. Grade de 8 px com meio passo de 4. Alvos de pelo menos 24 px, e 32 px ou mais nas ações principais. Barra de 52 px, flutuante.

## Tipografia

Inter 10 pt na interface, com Noto Sans para outros alfabetos, e JetBrains Mono 10 pt em código. Título de página 26 pt/600, seção 13 pt/600, rótulo secundário em `textSecondary`.

## Movimento

| Ação | Duração |
|---|---|
| Pressionar | 90 ms |
| Passar o ponteiro | 120 ms |
| Entrar | 220 ms |
| Sair | 160 ms |
| Janelas e visão geral | Curvas do KWin, 200 a 300 ms |

Curva `OutCubic`, sem elasticidade. Os tempos dos plasmoides seguem a velocidade de animação do sistema: com "Reduzir movimento", todos viram zero.

## Perfis

| Perfil | Desfoque | Animação | Quando |
|---|---|---|---|
| Glass Ultra | 12 | Normal, com lâmpada ao minimizar | Só por escolha |
| Glass Balanced | 8 | Normal | Padrão com aceleração |
| Performance | Desligado, superfícies opacas | Desligada | Padrão sem aceleração e em gráficos seguros |

## Ícones

`desktop/theme/icons.py` desenha o tema `cezbyte`: ladrilho escuro com raio 15 em 64, traço 4 e um acento. Pastas são amarelas. O restante vem do Breeze Dark.

O KDE encurta `folder-new` até `folder` dentro do nosso tema antes de olhar o Breeze. `/usr/local/lib/zyos/icons` cria ligações para os nomes derivados durante o build.

## Papéis de parede

`desktop/theme/wallpapers.py` calcula os sete: Black Glass, Obsidian, Golden Horizon, Crimson Core, Carbon, Liquid Metal e Dark Architecture, em Full HD, QHD, 2560×1600 e 4K. Não há imagem de terceiros.

## Componentes

| Componente | Pacote | Base nativa |
|---|---|---|
| Barra | layout do look-and-feel | Painel, tarefas, bandeja e relógio do Plasma |
| Menu iniciar | `org.cezbyte.launcher` | Modelos do Kicker, KRunner, gerenciador de sessão |
| Central de controle | `org.cezbyte.controlcenter` | NetworkManager, BlueZ, PulseAudio, PowerDevil, MPRIS, notificações |
| Personalização | `zyos-desktop --personalize` | Comandos e scripts do próprio Plasma |

Na central, um módulo só aparece quando o recurso existe. Nada é simulado.
