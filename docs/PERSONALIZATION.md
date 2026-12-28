# Personalização opcional na Alpha 7

O [guia atual do ZyOS Motion](MOTION-REPORT.md) explica como escolher mídias e perfis no diálogo **Galeria e editor**. Também é possível aplicar o plugin ao desktop. O modo clássico e o fundo do sistema continuam padrão. Os limites e botões da seção histórica abaixo valem para o fluxo legado.

## Referência da Alpha 6

## ZyOS Motion Wallpaper

Abra **Configurações do sistema → Bloqueio de tela → Aparência** e escolha **ZyOS Motion Wallpaper** em **Tipo de papel de parede**. Clique em **Escolher vídeo**, selecione um MP4, MKV ou WebM local e confira a prévia. Ajuste o preenchimento e o limite de quadros. **Aplicar** grava a escolha pelo KDE. A prévia roda por até cinco segundos na janela ativa quando solicitada ou após a importação. O plugin protege o desktop de reprodução acidental caso também apareça no catálogo de fundos do Plasma.

- O padrão continua sendo a imagem Black Glass. O vídeo fica restrito ao bloqueio da sessão do usuário. A tela pública do SDDM permanece inalterada.
- A importação gera um loop silencioso dos primeiros cinco segundos, com dimensões máximas de 1280 × 720. O limite de entrada é 512 MiB. O FFmpeg instalado precisa conseguir decodificar a primeira faixa de vídeo. Arquivos incompatíveis, remotos, links simbólicos ou clipes curtos demais podem ser rejeitados.
- O limite padrão é 15 FPS. Há opções de 24 e 30 FPS. Na bateria, o modo econômico exibe a imagem padrão. Desmarque a opção de preenchimento para ajustar o quadro inteiro à tela.
- **Substituir vídeo** prepara outra prévia. Uma nova importação bem-sucedida descarta prévias antigas e preserva o clipe aplicado. Remover o arquivo de origem não apaga o trecho preparado.
- **Remover clipes** ou `zyos-motion --remove` apaga as cópias preparadas em `$XDG_DATA_HOME/zyos-motion` (normalmente `~/.local/share/zyos-motion`) após confirmação. A exclusão é imediata, inclusive se cancelar as configurações depois. O arquivo original é preservado. Para restaurar o fundo padrão, selecione **Imagem → ZyOS Black Glass** e aplique.

### Isolamento e limites

`zyos-motion` recusa root e usa o Bubblewrap sem rede, com entrada local por descritor, lista restrita de protocolos e sem acesso ao diretório pessoal além da pasta temporária de saída. Os limites por importação são 30 segundos de CPU, 45 segundos de tempo total, 1,5 GiB de espaço de endereçamento e 150 arquivos de até 1 MiB cada. Os namespaces de usuário precisam estar disponíveis. Falhas de isolamento interrompem a importação. O caminho do vídeo permanece fora da configuração do bloqueio. A importação usa CPU para evitar repassar dispositivos ao ambiente isolado.

O KScreenLocker recebe o identificador do trecho e abre JPEGs assíncronos sem cache persistente do Qt. O plugin não recebe eventos de teclado nem controla a autenticação. A animação acompanha a visibilidade da janela e as apresentações de quadros do compositor. A ausência de apresentação por 450 ms pausa a solicitação de imagens. Erro de leitura ou cinco atrasos consecutivos no carregamento acionam o fundo estático. O processo de importação termina antes da prévia. O encerramento do greeter libera os recursos da reprodução.

## Widgets do Plasma

O layout do ZyOS mantém o modo de edição nativo. Nenhum novo widget é inserido automaticamente. Clique com o botão direito no desktop e escolha **Entrar no modo de edição → Adicionar widgets**. Outra opção é usar `zyos-widgets --edit` seguido de `zyos-widgets` para abrir o catálogo. O segundo comando também fecha o catálogo. Arraste o widget até o monitor desejado. No modo de edição use as alças para mover ou redimensionar e o menu de configuração para ajustar preferências ou remover.

Saia da edição para fixar o posicionamento normal, ou use `zyos-widgets --done`. O Plasma grava o layout por usuário em `~/.config/plasma-org.kde.plasma.desktop-appletsrc`. Para voltar ao desktop anterior, retire apenas os itens adicionados. Antes de remover notas, copie qualquer texto que queira preservar. Para restauração integral, guarde uma cópia desse arquivo e restaure com a sessão Plasma encerrada. Dados próprios dos widgets podem ficar em outros arquivos.

O catálogo Debian inclui relógio digital, calendário, monitor do sistema, bateria, notas, inicialização rápida, visualização de pasta, controle de mídia e volume. Sensores, autonomia, eventos e reprodução dependem das respectivas fontes. Para desenvolvimento, use **Sessões do Kate** e **Visualização de pasta** apontando para os projetos. A integração não consulta Git ou servidores periodicamente.

## Validação

Execute `python3 tests/next/test_personalization.py -v` como usuário comum. A conversão requer FFmpeg 7 e Bubblewrap. O teste opcional de prévia usa PyQt6 com Qt 6.8 ou superior.

A imagem de referência contém Plasma 6.3.6, libkscreenlocker6 6.3.5 e os widgets listados. Os oito testes locais cobrem importação em três contêineres, entrada 4K, rejeição de conteúdo inválido, substituição com falha, remoção, controles D-Bus simulados e prévia Qt fora da tela. O teste da prévia compara o fundo Black Glass renderizado em pausa com o exibido após a remoção dos quadros. A [matriz de instalação](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52177432676) confirmou em BIOS e UEFI o bloqueio estático, duas alternâncias de quadro do vídeo, o fim do processo de bloqueio e o retorno à sessão. O relógio foi recuperado no boot seguinte e removido pelo teste. Ainda faltam a seleção manual pelo módulo do KDE, DPMS, suspensão, bateria e vários monitores. Não há medições de consumo em hardware.
