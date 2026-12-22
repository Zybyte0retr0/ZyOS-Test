# ZyOS Core 0.4.3 · CEZBYTE

Sistema operacional experimental x86-64 desenvolvido pela CEZBYTE para programar em uma VM.
O kernel, os carregadores BIOS e UEFI, os drivers, o sistema de arquivos, as fontes
bitmap, o compositor, a linguagem Zy e os aplicativos são próprios. A ISO contém
apenas os dois caminhos de boot e o Core. Não há Linux, ambiente de distribuição,
bibliotecas do Windows, Wine ou ReactOS na imagem.

## Primeiro uso no QEMU

No kit, extraia todos os arquivos e execute **iniciar.cmd** no Windows ou
**sh iniciar.sh** em um terminal na pasta do kit. Ambos usam QEMU instalado
no computador e disponível no PATH. Os lançadores usam SeaBIOS, o disco virtual
fornecido e rede desativada. Mantenha a mesma imagem de dados ao reabrir.
Para encerrar use F10 e Enter. Ctrl+Alt+G libera o mouse no QEMU.

O painel de partida mostra o firmware e três etapas reais de inicialização.
Os anéis marcam a conclusão de cada etapa. Os percentuais contam etapas
concluídas e não estimam tempo restante. A tela avança sem pausa artificial.

Para experimentar só a ISO sem persistência, use o comando abaixo.

```sh
qemu-system-x86_64 -accel tcg -m 64 -vga std -nic none -boot d -cdrom ZyOS-Core-0.4.3-x86_64.iso
```

O CD El Torito virtual também inicia via OVMF x64 sem Secure Boot. Para uma VM UEFI,
use uma cópia privada das variáveis do firmware. Exemplo para uma instalação com os
dois arquivos OVMF de 4 MiB em /usr/share/OVMF e disco do kit no diretório atual.

```sh
qemu-system-x86_64 -accel tcg -m 64 -vga std -nic none -boot d \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive if=pflash,format=raw,snapshot=on,file=/usr/share/OVMF/OVMF_VARS_4M.fd \
  -cdrom ZyOS-Core-0.4.3-x86_64.iso \
  -drive file=ZyOS-Core-0.4.3.img,format=raw,if=ide,index=0
```

Use só arquivos de disco virtual. A versão destina-se à máquina PC i440FX do QEMU
com VGA padrão e PS/2. O firmware pode iniciar de USB. O kernel ainda não dispõe de driver USB próprio ou instalador. Hardware físico não validado.
A área de trabalho é 1024 × 768 BGRX de 32 bits. Entrada de texto com layout
americano. A interface inclui caracteres acentuados em português. O relógio usa o RTC.

## Comece programando

1. Pressione **F8**. O arquivo `demo.zy` já contém um exemplo com realce e números de linha.
2. Pressione **F11**. O compilador gera bytecode em memória e abre o Terminal com
   os quadrados 1, 4, 9, 16 e 25. Para trabalhar lado a lado, use **Alt+→** no Terminal,
   depois **F8** e **Alt+←** no editor.
3. No Terminal, digite `code exemplo.zy`. Digite o programa abaixo, salve com **Ctrl+S**
   e rode com **F11**. A saída esperada é 55. Para repetir, use `run exemplo.zy`.
4. Consulte o guia com `cat guia.txt`. No F4, selecione o arquivo desejado e use E para editar o código.

```text
# Soma dos primeiros dez inteiros positivos
s = 0
i = 1
while i < 11
  s = s + i
  i = i + 1
end
if s = 55
  print "Resultado"
  print s
end
```

Zy usa uma instrução por linha, variáveis de a até z inicializadas em zero, inteiros
de 32 bits com retorno modular, parênteses, +, -, *, /, %, <, > e =. Em expressões,
= testa igualdade. Também há let opcional nas atribuições e comentários iniciados por #.
O compilador informa a linha em erros. Limites por execução de 512 instruções de bytecode,
2 KiB para literais, 16 blocos aninhados e 64 mil passos. O bytecode não é um EXE.
Não há compilador C ou conjunto completo de ferramentas de desenvolvimento.

## Usar a área de trabalho

| Atalho | Função |
|---|---|
| F1 ou Windows esquerda | Iniciar, busca por trecho, sem diferenciar acentos, setas e Enter para abrir |
| F2 | Terminal. Digite `ajuda`. ↑ e ↓ recuperam até 12 comandos por aba |
| Tab, Ctrl+Tab, Ctrl+C | Completar no Terminal, trocar entre três abas, interromper o programa da aba |
| F3 | Notas. Clique para posicionar o cursor, edite com as setas, Backspace e Del |
| F4 | Arquivos. ← e → filtram. ↑ e ↓ selecionam. Enter abre. E edita o código-fonte |
| N, P, Del em Arquivos | Criar nota, criar programa, solicitar exclusão. S confirma, N cancela. Os quatro arquivos iniciais são protegidos |
| F5 | Sistema. Firmware, páginas livres da arena, tarefas Zy, arquivos e rede |
| F6 | Segurança. Ver estado do volume, rede, execução e privacidade. Enter abre a ferramenta indicada |
| F7 | Toolkit. Bytes, texto e CRC32. Setas laterais trocam o arquivo e verticais rolam os bytes |
| F8, F11 | Abrir Código, executar Zy ou visualizar um .html a partir do editor |
| F9 | Configurações. Tab alterna entre Personalização, Sistema, Jogos, Sobre o Sistema e Papel de parede |
| F9, depois P | Papel de parede. S usa as cores do sistema e M escolhe a imagem importada |
| Ctrl+F e Ctrl+G | Buscar texto ou ir à linha em Código e Notas. Enter percorre os resultados e Esc volta ao texto |
| Ctrl+Z e Ctrl+Y | Desfazer e refazer até 48 alterações de caracteres por arquivo durante a sessão |
| Home, End e Tab | Início da linha, fim da linha e dois espaços no editor |
| Alt+↑ e Alt+F4 | Maximizar ou restaurar, fechar janela |
| Ctrl+S | Sincronizar os arquivos, temas e preferências quando houver ZyFS |
| F10 | Energia. Setas para escolher a ação, Enter confirma. Esc cancela |
| Alt+Tab | Manter Alt e pressionar Tab para percorrer prévias. Soltar Alt ativa a janela |
| Alt+← ou Alt+→ | Encaixar a janela na metade esquerda ou direita |
| Esc | Ocultar a janela ou fechar o menu |

O menu e a barra têm ícones fixos. A linha sob o ícone indica janela aberta.
Um clique no ícone ativo minimiza a janela. O canto direito da barra mostra a
área de trabalho. Arraste o título até as laterais para encaixar ou ao topo
para maximizar. Arraste as laterais, a borda inferior ou os cantos de baixo
para redimensionar uma janela solta. O editor e o Terminal ajustam as linhas e
colunas à área disponível. Os outros aplicativos ajustam a escala do conteúdo.
O tema e a tipografia são desenhados no framebuffer, sem carregar
o protótipo HTML ou fontes externas.

Comandos úteis incluem `ls`, `cat notas.txt`, `editar ideias.txt`, `salvar`,
`hex notas.txt`, `tarefas`, `exe ola.exe`, `web index.html`, `cpu`, `hora`,
`eco texto`, `limpar`, `arquivos`, `seguranca`, `system`, `config` e `energia`.

## Aparência e identidade

- **F9** abre Personalização. Clique numa miniatura ou use ← e →. O padrão da
  CEZBYTE é Dark Tactical, chamado Tactical na tela. Cyber mantém o laranja.
  Oceano, Ametista e Pessoal completam os cinco perfis. Todos são editáveis.
- Clique em Primária, Secundária ou Fundo e escolha uma amostra. Também pode usar
  ↑ e ↓, Enter e seis dígitos hexadecimais. Esc cancela a digitação. Aplique de
  0 a 60% de transparência pelo controle ou pelas teclas de menos e de igual.
  R restaura as cores e a transparência do perfil atual.
- **G** alterna o vidro automático, o modo opaco e o desfoque manual. O Core tem
  apenas framebuffer de CPU, então o automático usa transparência simples.
  A mistura sobre janelas de fundo é reduzida para manter o texto legível.
  No desfoque manual a composição volta à transparência durante o arraste.
- **F9 → Tab** abre Sistema. Use o mouse ou as teclas 1 a 5 para alternar grade,
  relógio, ícones, papel de parede e permissão de rede. O texto ZyOS Core à esquerda
  da barra abre Sobre o Sistema. Tab também dá acesso às notas de jogos.
- As mudanças aparecem na hora. O ZyFS usa uma extensão de 96 bytes com CRC
  em cada cabeçalho já reservado. Um volume anterior continua legível. Se a
  extensão faltar ou tiver erro, o Core usa os perfis de fábrica. Faça uma
  cópia da imagem antiga com a VM desligada antes de testar outra versão.
- Sobre o Sistema identifica a CEZBYTE em texto sobre preto, sem imagem. O átomo
  do botão Iniciar tem uma máscara de 40 × 40 gerada por `tools/atom.py`.
  `assets/themes.json` define os valores de fábrica, incorporados no build.
  Restaurar repõe esses valores, sem apagar outros perfis.

## Papel de parede

Em **Configurações → Papel de parede** (F9 e depois P), clique na miniatura ou use
as teclas seguintes.

- **S** seleciona **Do sistema**. As faixas de luz mudam assim que você edita a
  cor primária, a secundária ou o fundo, inclusive ao restaurar uma paleta.
- **M** seleciona **Minha imagem**. A grade do sistema fica oculta e as cores da
  imagem não mudam com as janelas e a barra. A escolha permanece no ZyFS.
  A opção fica indisponível quando não há uma imagem válida no disco.
- **Ctrl+S** grava as preferências imediatamente. A opção 4 da aba Sistema ainda
  permite desligar o papel de parede. Escolher uma miniatura volta a ativá-lo.

### Importar uma imagem pessoal

O kit já traz a ilustração de exemplo Horizonte no disco virtual. O fundo padrão
continua sendo **Do sistema**. Para trocar a ilustração por uma foto, desligue a
máquina virtual pelo menu Energia. Na pasta extraída do kit, use Python 3 com
Pillow 9.1 ou superior no computador que executa o QEMU. O importador aceita
PNG, JPEG e WebP estáticos de até 4 MiB e 16 milhões de pixels. No Windows, use `py` se for o nome do Python no PATH.

```sh
python3 tools/disk.py pessoal.img --base ZyOS-Core-0.4.3.img --wallpaper "foto.jpg"
```

Abra **iniciar-pessoal.cmd** no Windows ou execute **sh iniciar-pessoal.sh**.
Pressione **F9**, **P**, **M**. Continue usando esse lançador para reabrir a cópia
com suas alterações. O lançador original continua abrindo o disco anterior.
Para preservar os dados da 0.4, indique a imagem de dados antiga em `--base`.
Para importar outra foto depois, com a VM desligada, renomeie `pessoal.img` para
um nome livre, por exemplo `anterior.img`, e use esse arquivo como base.

A importação exige um novo arquivo de destino. Ela mantém a foto original, os
arquivos do volume e a configuração dos temas. O ajuste centralizado corta o
excesso e mantém as proporções. A cópia no disco usa RGB de 24 bits em
512 × 356, ampliado no Core para 1024 × 712, a área acima da barra. Não há
alteração de matiz ou saturação ao mudar de tema. O disco contém a imagem
importada e os documentos pessoais. Evite compartilhar esse arquivo.

## Documentos e atalhos da versão 0.4.2

Em Notas ou Código, **Ctrl+N** cria um documento. Salve pelo botão ou com
**Ctrl+S**. Use **Ctrl+H**, digite a expressão, confirme e digite a troca.
**Alt** com as teclas A, E, I, O, U, C, N, M, Q ou W insere á, é, í, ó, ú,
ç, ã, õ, â ou ê. Esse é um conjunto limitado para o teclado US.

Em Arquivos, use Ctrl+F para pesquisar, R para renomear um arquivo próprio, C e V
para copiar e colar, I para ver ID e revisão, Backspace para subir. Para criar
uma pasta e um documento no Terminal, use uma linha de cada vez.

```text
mkdir ação um
cd ação um
editar café.txt
```

Depois de escrever e salvar, volte com F2. Use `mv café.txt>versão.txt`,
`pwd`, `ls` e `cat versão.txt`. As pastas compartilham o diretório atual entre
Terminal e Arquivos. Nomes são únicos no volume inteiro. O volume pode ser
exportado um texto de cada vez, com a VM desligada. Exemplo no kit extraído

```sh
python3 tools/export.py ZyOS-Core-0.4.3.img versão.txt saida.txt
```

O utilitário exige um destino novo. Para um volume antigo, faça uma cópia
antes de abrir. A versão anterior não entende a hierarquia nem preserva os
metadados novos quando grava. O comando `autosave off` desliga a gravação
automática. Ainda é possível salvar por Ctrl+S ou ao encerrar. Use `autosave on`
para reativar. **RAM** indica uma sessão temporária.

O navegador aceita setas horizontais para voltar e avançar. O botão + guarda
um favorito da sessão. Use Fav para abri-lo. F6 mostra o estado local do Core
e as limitações de rede, privacidade e isolamento.

## Dados e memória

- A bandeja exibe RAM quando o volume não está montado. Nesse modo os dados
  se perdem ao reiniciar. Com ZyFS, a gravação é automática após cerca de 0,8 s
  sem edição, por Ctrl+S ou ao sair por Energia. Verifique o indicador Salvo no editor.
- O ZyFS 1 usa um arquivo raw de 1 MiB no IDE primário. O driver ATA PIO verifica
  o prefixo QEMU, o tamanho e a identificação privada. Não inicializa um disco
  desconhecido. O setor 0 identifica o volume. Os setores 1 e 129 são cabeçalhos
  de bancos alternados. Grava-se o corpo inativo, envia-se FLUSH, grava-se o
  cabeçalho com geração e CRC32 e envia-se novo FLUSH. Na abertura vence a
  geração válida mais recente. CRC32 detecta danos acidentais. Faça backup da
  imagem com a VM desligada.
- Limite total de 12 itens incluindo pastas, nomes de até 19 bytes, 4.095 bytes de
  texto ou 4.096 de binário por arquivo. O painel lateral usa filtros por tipo.
  Para criar outra imagem a partir dos fontes, use
  `python3 tools/disk.py novo.img`. O utilitário exige um nome inexistente.
- A arena de 48 páginas de 4 KiB aloca blocos contíguos zerados e recupera páginas
  de programas terminados. O espaço do framebuffer e as estruturas estáticas
  ficam fora da arena. O escalonador cooperativo roda armazenamento, rede quando
  disponível e três máquinas Zy com fatias de 64 instruções. O kernel ainda
  compartilha um único espaço privilegiado. Convidado é uma sessão sem autenticação.

## Navegador

Use o botão **Jogar** ou `web zyos://jogo` para abrir Circuito. Funciona sem
rede. Veja [jogos, aceleração no hospedeiro e limitações](GAMES.md).

Use `rede` no Terminal ou clique no ícone do monitor na bandeja para consultar
o estado do adaptador. A indicação verde se refere ao link virtual disponível.
Ela não confirma acesso à internet. F9 e 5 bloqueiam ou permitem o tráfego da
pilha de rede do Core. O ZyFS guarda essa preferência. Para uma VM sem adaptador
use `-nic none`, como nos lançadores do kit.

Use `web index.html` para abrir uma página local. `code index.html` e F11 permitem
editar e visualizar. O leitor oferece h1, h2, p, div, li, br, algumas entidades e
cor inline como `<p style="color:#65ff9a">Teste</p>`. As setas rolam a página.

Para o laboratório HTTP, substitua `-nic none` na linha do QEMU por
`-netdev user,id=n -device virtio-net-pci,netdev=n,disable-modern=on,romfile=`.
Em uma pasta de teste contendo só um index.html público, execute no hospedeiro
`python3 -m http.server 8000 --bind 127.0.0.1` e digite no Terminal do ZyOS
`web http://10.0.2.2:8000/`. Use apenas conteúdo de teste confiável.

O driver PCI virtio-net legado usa filas RX/TX. O cliente próprio usa o endereço
fixo 10.0.2.15, gateway 10.0.2.2, ARP, IPv4, TCP e GET HTTP/1.0 por IP numérico.
Aceita uma conexão de cada vez e até 8.191 bytes incluindo cabeçalhos, com fim
por fechamento da conexão. Não há retransmissão TCP completa, DHCP, DNS, TLS,
JavaScript, formulários nem suporte geral à web. Não envie credenciais.

## Construir a partir dos fontes

No diretório zyos-core use GCC x86-64, GNU binutils com elf_x86_64 e i386pep,
NASM, Make, Python 3.9+, Pillow 9.1+, Inkscape, mtools e xorriso. Para os testes use Bash, QEMU com
SeaBIOS e OVMF de 4 MiB, e compilador com sanitizadores para o teste de unidade.
As ferramentas do hospedeiro ficam fora da ISO. Os testes procuram os arquivos
de firmware em `$SYS/share`, com SYS igual a /usr por padrão.

```sh
make -j4
make kit
python3 -u tools/measure.py
python3 tools/disk.py laboratorio.img --exe build/ola.exe
(cd build && sha256sum -c ZyOS-Core-x86_64.iso.sha256)
```

O nome local é `build/ZyOS-Core-x86_64.iso`. O alvo `make verify` compara
os bytes da ISO com uma recompilação limpa e executa os testes. A época fixa dos
metadados de mídia evita variações por relógio. Use as mesmas ferramentas para
reproduzir o binário. O alvo `make kit` também monta o pacote para o QEMU. O build usa C independente
de runtime e assembly. O linker e a verificação de relocações protegem a entrada
UEFI. Consulte [validação e métricas](TESTES.md) e [compatibilidade PE](WINDOWS.md).

| Área | Fontes |
|---|---|
| Inicialização | boot/cd.asm, boot/entry.asm, boot/kernel.ld, boot/efi.c, kernel/startup.c e tools/boot_art.py |
| Dispositivos e memória | kernel/platform.c, runtime.c, storage.c e net.c |
| Interface | kernel/main.c, ui.c, theme.c, assets/, tools/style.py, tools/fonts.py e tools/wallpaper.py |
| Aplicativos | kernel/apps.c, security.c e web.c |
| Programação | kernel/zy.c, pe.c e examples/ola.asm |
