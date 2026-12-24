# Alterações do ZyOS

## 1.0.0-alpha.5 · em desenvolvimento

- Assinatura visual CEZBYTE no rodapé do menu iniciar e na tela de instalação.
- Assinatura digital das versões preparada: ISO e somas assinadas no job de publicação. Só passa a valer quando a chave da CEZBYTE existir. Veja [Assinatura](docs/ASSINATURA.md).

## 1.0.0-alpha.4 · Vidro nas janelas

- Vidro nas janelas do sistema: em Arquivos, Boas-vindas, Personalização, Ajustes e Developer Center, título, ferramentas e lateral formam uma folha única de vidro. O conteúdo continua opaco. A barra de título é translúcida em todos os aplicativos.
- Barra, menu iniciar e Central mais transparentes, com luz na borda superior. O efeito de contraste do KWin, que o tema supunha ativo e não estava, agora é ligado. O vidro não fecha mais quando uma janela encosta na barra. A Central carrega no início da sessão e abre no tamanho certo.
- Auditoria: oito achados de gravidade baixa, cinco corrigidos e três mantidos ou descartados com motivo, em `handoff.md`.

## 1.0.0-alpha.3 · Black Glass

- Black Glass: menu iniciar, Central de controle e Personalização próprios sobre os modelos nativos do Plasma, tema de ícones, sete papéis de parede, fonte Inter, alto contraste e três perfis visuais. Login, bloqueio e instalador seguem a mesma identidade. Veja o [sistema de design](docs/design/DESIGN_SYSTEM.md).
- Instalador: volta a abrir. Nas Alphas 1 e 2 ele encerrava antes da primeira tela. Senhas válidas são aceitas, o fuso inicial é São Paulo e os links levam ao projeto ZyOS. O build abre o instalador real e valida uma senha. As opções de criptografia e entrada automática mostram a caixa de seleção no tema escuro. A sessão Live não suspende sozinha, para não interromper uma instalação em notebook.

## 1.0.0-alpha.2 · Tema CEZBYTE

- Tema CEZBYTE derivado de tokens para Plasma, KWin, Konsole e aplicativos próprios, com perfil leve em renderização por software. Noite e Dia continuam disponíveis.
- Logo oficial no boot, no menu, na Central, no instalador e em Sobre o Sistema.
- Instalador: lista de remoção de pacotes corrigida e simulada no build. O instalador, porém, não abre nesta versão. Opções de boot preservadas e detecção de outros sistemas ligada.
- A sessão Live não bloqueia mais a tela. `zyos update` recebe kernels novos e a identidade sobrevive às atualizações da Debian.
- Firmwares NVIDIA, Broadcom e Intel SOF, microcódigos e idiomas do Chromium.

## 1.0.0-alpha.1 · Linux

Base Debian 13 em paralelo ao Core preservado, kernel Linux, Plasma, Live híbrido, Chromium, ferramentas de desenvolvimento, utilitários Qt e Calamares. Consulte docs/TEST-REPORT.md antes de usar a imagem.

## 0.4.3 · ISO híbrida

- Boot por CD e USB virtual com BIOS Legacy e UEFI x86-64. O MBR próprio reutiliza o carregador BIOS e a ESP compartilha o executável com a árvore ISO.
- [Medições](docs/evidencias/0.4.3/release.md) e [pré-release automática](docs/PUBLICACAO.md) com kit QEMU, Web e SHA-256.

## 0.4.2 · CEZBYTE

- Recuperação do Core 0.4.1 do conjunto local de 47 arquivos, com igualdade binária comprovada. Boot observável em COM1, validação de memória, falhas de CPU e inspeção do catálogo e dos binários.
- O ZyFS passou a manter pastas, identificadores, datas e revisões. Preserve cópias dos volumes antes de usá-los com versões antigas. O limite de 12 itens inclui pastas.
- Notas e Código recebem texto acentuado e botão Salvar. Arquivos e Terminal compartilham a pasta atual. O painel Segurança informa capacidades verificáveis. Histórico de páginas e favorito são da sessão.
- O HTML autônomo substitui o protótipo. Documentos usam IndexedDB com tratamento de conflitos. Os módulos descontinuados já retirados na cópia local seguem inativos. Nenhum banco pessoal foi limpo.
- Novos alvos de compilação, testes e CI. Veja [testes](docs/TESTES.md) e [histórico do Core](zyos-core/CHANGES.md).
