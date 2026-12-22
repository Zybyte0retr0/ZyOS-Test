# Arquitetura do ZyOS · CEZBYTE

## Core x86-64

O Core combina C freestanding e Assembly. A mesma ISO contém duas entradas
El Torito sem emulação. Cada uma inicializa o kernel próprio com o endereço
do vídeo, a distância entre linhas em pixels e o identificador do firmware.
Os dois carregadores recuperados já atendiam à máquina virtual alvo. Mantê-los
preserva o caminho de inicialização e evita acrescentar um carregador externo.

Os caminhos de código desta seção são relativos a `zyos-core/`.

### Do CD ao kernel

| Etapa | SeaBIOS | UEFI x64 |
|---|---|---|
| Entrada | `boot/cd.asm` em `0x7c00`, via `bios.img` | `EFI/BOOT/BOOTX64.EFI` na FAT de `efi.img` |
| Formato | O linker usa `boot/kernel.ld` e produz ELF64. O carregador lê a versão plana a partir do byte 2048 de `bios.img` | Executável PE32+ com o kernel incorporado. `boot/efi.c` recebe a tabela de serviços pela ABI x64 do UEFI |
| Preparação | Consulta E820, lê o CD, escolhe VBE, habilita A20, paginação e modo longo | Consulta GOP, obtém o mapa e encerra os serviços de boot. Uma chave de mapa expirada permite até três tentativas ao todo |
| Transferência | `boot/entry.asm` verifica a RAM, zera a BSS e salta para `kernel()` | Após `ExitBootServices`, o carregador chama `kernel()` e preserva `ResetSystem` para energia |

A entrada comum usa a convenção System V AMD64. O Core usa endereçamento relativo
ao registrador de instrução e código sem red zone. O ambiente de referência é
QEMU PC i440FX com VGA padrão e dispositivos PS/2. O ensaio UEFI usa OVMF sem
Secure Boot e uma cópia temporária das variáveis. A validação abrange máquinas
virtuais e não comprova suporte a instalação física.

### Memória

Em BIOS, o mapa E820 aceita até 128 registros. A entrada exige que uma região
utilizável cubra cada intervalo reservado e rejeita a interseção com trechos
reservados pelo firmware. A janela baixa `[0x1000, 0x90000)` contém tabelas de
página, carregador, código a partir de `0x10000` e pilha. A BSS vai de
`0x100000` até o símbolo `bss_end`. O mapeamento identidade de 4 GiB inclui
o vídeo e áreas de dispositivos. Somente uma pequena parte da RAM é alocável.

Em UEFI o firmware reserva as páginas da imagem. O carregador valida o passo
dos descritores, exige que a arena caiba integralmente em um intervalo
`EfiLoaderCode` ou `EfiLoaderData` e rejeita um framebuffer que a sobreponha.
O mapa tem um limite de 128 KiB. Os dois caminhos conservam a arena dentro
da BSS, separada do código, da pilha e das estruturas de inicialização.

`kernel/runtime.c` oferece 48 páginas de 4 KiB, 192 KiB no total. Cada pedido
busca páginas contíguas, zera o bloco e devolve um ponteiro nulo em caso de
falha. Uma liberação exige o início de um bloco ativo. O contador do painel
Sistema mede as páginas disponíveis dessa arena. O armazenamento, o interpretador
de executáveis, a máquina virtual Zy e as filas de rede compartilham o espaço.
`tools/unit.c` cobre pedidos inválidos, esgotamento, devolução e reutilização.

### Entrada, eventos e tempo

`kernel/platform.c` instala a tabela de interrupções e programa o PIT a
aproximadamente 100 Hz. O PIC entrega apenas a IRQ0. O controlador PS/2 é
consultado em lotes de até 64 bytes por ciclo. A inicialização confere as
respostas do teclado e do mouse. O mouse usa pacotes de três bytes, movimento
relativo e botão esquerdo. O teclado usa a disposição americana com combinações
para acentos em português.

`kernel/main.c` processa eventos e chama o escalonador cooperativo. A fila
aceita até oito tarefas e alterna o primeiro atendimento a cada passagem.
Cada tarefa precisa devolver o controle. Aplicativos e drivers compartilham o
espaço de endereços do kernel. O processador aguarda uma interrupção em
`sti; hlt` durante o repouso.

A contagem de segundos começa com a ativação do PIT e pode divergir do tempo
de parede se a VM ficar suspensa. Os 32 bits do contador de pulsos voltam a
zero após cerca de 497 dias a 100 Hz. O relógio e as datas de documentos usam
o RTC da VM. O formato compacto guarda ano relativo a 2000, mês, dia, hora,
minuto e segundo em 6, 4, 5, 5, 6 e 6 bits. O ano de dois dígitos é interpretado
no intervalo de 2000 a 2063. Zero representa uma data indisponível.

### Vídeo e composição

O modo implementado é 1024 × 768, BGRX de 32 bits. VBE e GOP informam o passo
real entre linhas, que pode incluir preenchimento. O BIOS verifica as máscaras
de cor e os limites do endereço linear. O UEFI confere o formato e o tamanho
do framebuffer. Outros modos são recusados.

`kernel/startup.c` desenha os anéis em ponto fixo. A primeira tela ocupa
todo o quadro. A segunda atualiza o centro e a legenda. Com essa tela ainda
visível, `kernel/ui.c` compõe a área de trabalho em um único buffer de 3 MiB.
Só então atualiza o último trecho do painel diretamente no vídeo e apresenta
o quadro composto. O progresso conta etapas concluídas, sem temporizador
visual ou atraso de apresentação.

Na sessão, a ordem de desenho é fundo, ícones, janelas, barra, menu,
alternador e ponteiro. Mover o ponteiro e atualizar o relógio geralmente
exige copiar apenas as áreas alteradas. O desfoque manual usa amostras do
buffer e cede lugar à transparência simples durante o arraste. A composição
é feita pela CPU.

### Diagnóstico de partida

`make run` e `make run-uefi` encaminham COM1 ao terminal. Para separar os
registros em uma invocação manual do QEMU, use `-serial file:serial.txt`
e `-debugcon file:debug.txt`. A serial usa 115200 8N1 e o segundo canal
usa a porta `0xe9`. Se a UART parar de responder, o kernel limita a espera
e continua com o segundo canal.

| Marcador | Condição observada |
|---|---|
| `LOADER BIOS` ou `LOADER UEFI` | O carregador começou antes de consultar o vídeo |
| `KERNEL_ENTERED` e `MEMORY_MAP …` | A entrada comum recebeu a configuração da plataforma e o caminho de memória foi validado |
| `VIDEO_READY`, `INPUT_READY` ou `INPUT_LIMITED`, `BOOT PLATFORM` | 33%. Vídeo preparado e resultado da inicialização PS/2 conhecido |
| `STORAGE_READY` ou `STORAGE_VOLATILE`, `BOOT STORAGE` | 67%. Decisão de montagem. A confirmação de gravação é separada, por `ZYFS SAVED` |
| `BOOT READY` | 100%. Área de trabalho composta e tarefas da sessão registradas |
| `FRAME`, `DESKTOP_READY`, `DESKTOP` | Quadro transferido ao vídeo. A interação é testada separadamente |

O prefixo `PANIC` identifica uma falha de inicialização ou uma exceção
terminal. A tabela da CPU trata os vetores de 0 a 31. Após `PANIC CPU`,
`VECTOR`, `ERROR` e `RIP` registram o vetor, o código de erro ou zero e o
endereço de instrução em hexadecimal. Uma falha de página também registra
`CR2`. A CPU fica parada para inspeção. Não há recuperação de exceções,
pilha de emergência nem garantia de diagnóstico antes da instalação da tabela.

### Ensaios negativos independentes

A cópia de integração de desenvolvimento usada nos ensaios abaixo gerou uma
ISO de 409.600 bytes com SHA-256
`9b0b1325b2c786608eccf97399350c76222531d1074a9eceaa832c9c0a761dd5`.
Confira a assinatura de cada nova distribuição em `dist/SHA256SUMS.txt`.
Os ensaios usaram QEMU 10.0.13 com TCG. A injeção de falha destina-se
exclusivamente a uma VM descartável sem documentos pessoais.

| Variação | Resultado observado |
|---|---|
| SeaBIOS com 4 MiB de RAM | `PANIC BIOS MEMORY` antes da limpeza da BSS |
| SeaBIOS com `-vga none` | `PANIC BIOS VIDEO` indicando o formato obrigatório |
| Comando `nmi` do monitor QEMU após `DESKTOP_READY` | Em BIOS e UEFI, `PANIC CPU` e vetor 2 nos dois canais |
| RTC em 2026 ou 2063 | Ano correto nos metadados de uma nota gravada no ZyFS |
| RTC em 2064, 2086 ou 2099 | Conteúdo preservado e data marcada como indisponível |

Para reproduzir a falta de memória, na raiz do projeto após `make iso`,
rode o comando abaixo e aguarde o diagnóstico na serial. A VM fica parada.
Digite `quit` no monitor para encerrá-la.

```sh
qemu-system-x86_64 -machine pc -accel tcg -m 4 -nic none -vga std \
  -boot order=d -cdrom "dist/ZyOS-Core-$(make -s version)-x86_64.iso" \
  -serial file:serial.txt -debugcon file:debug.txt -monitor stdio -display none
```

Com 64 MiB, substitua `-vga std` por `-vga none` para a prova de vídeo.
Para o ensaio de NMI, use 64 MiB e VGA padrão. Para testar o RTC, acrescente
`-rtc base=2086-06-27T12:55:00` e um volume ZyFS novo, escreva uma nota e
confira o campo `updated` com `read_volume()` de `zyos-core/tools/export.py`
após desligar a VM.

## Armazenamento e retomada

O ZyFS usa arquivos de disco virtual de 1 MiB. A montagem verifica o modelo ATA do QEMU, a identificação privada e os CRCs. O setor 0 identifica o volume. Cada banco tem um cabeçalho (setor 1 ou 129) e um corpo de 49.448 bytes. Uma gravação escreve o banco alternativo, exige FLUSH e só então publica o cabeçalho e confirma outro FLUSH. A maior geração válida vence. A região de foto começa no setor 257 e fica fora das gravações de documentos.

O cabeçalho conserva as cores no intervalo de bytes 16 a 111. A extensão dos bytes 112 a 411 acrescenta assinatura, CRC, contador e 12 registros de ID, revisão, criação, modificação, pasta pai e tipo. Datas ausentes usam zero. Volumes da 0.4.1 sem extensão recebem IDs e começam na raiz. A montagem rejeita ciclos, IDs repetidos e pais inválidos. Os nomes permanecem únicos em todo o disco. O limite é 12 itens, 19 bytes por nome e 4.095 bytes por texto. CRC detecta corrupção acidental e não oferece sigilo.

## Web

O gerador combina recursos do Core, CSS e scripts no HTML. O simulador processa eventos DOM e compõe janelas com CSS. O volume virtual usa transações IndexedDB para documentos e imagens. O número de revisão identifica alterações concorrentes. Preferências pequenas ficam em localStorage. Sem acesso ao banco o simulador usa memória temporária e permite exportar. O monitor distingue estimativas da origem, concorrência exposta pelo navegador e valores indisponíveis. Não há acesso ao kernel do computador ou ao volume da VM.
