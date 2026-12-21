# ZyOS Core 0.4.1 · CEZBYTE

[![ZyOS Core 0.4.1 com as três etapas de inicialização concluídas](docs/galeria/0.4.1/05-boot-bios-100.png)](docs/galeria/0.4.1/)

**[Ver as 16 capturas da 0.4.1](docs/galeria/0.4.1/)** · [Fundo do sistema](docs/galeria/0.4.1/#fundo-do-sistema) · [Imagem pessoal](docs/galeria/0.4.1/#imagem-pessoal)

O **ZyOS Core** é um sistema operacional próprio, desenvolvido pela **CEZBYTE**. Tem kernel, drivers, interface e aplicativos escritos do zero em C e Assembly, sem componentes de distribuições Linux. O Linux só é usado como ambiente para compilar e testar.

A proposta é um sistema muito leve, com visual inspirado no Windows e foco em programação.

## Destaques

- **Leve:** ISO de 390 KiB e inicialização em menos de meio segundo no BIOS.
- **Boot próprio:** carregadores BIOS e UEFI próprios, sem GNU-EFI.
- **Visual no estilo Windows:** menu Iniciar com pesquisa e apps fixados, barra de tarefas com relógio, janelas que movem, minimizam, maximizam e encaixam nas bordas, Alt+Tab com prévia.
- **Botão Iniciar próprio:** átomo preto, amarelo e vermelho, sem usar o símbolo do Windows.
- **Temas:** cinco temas salvos, incluindo o padrão CEZBYTE (preto com amarelo e vermelho) e um personalizável.
- **Papel de parede:** o fundo do sistema acompanha as cores do tema, e uma imagem própria do usuário mantém as cores originais.
- **Explorador de arquivos:** transparente, com desfoque opcional.
- **Sistema de arquivos ZyFS:** próprio e persistente em disco virtual, com recuperação de dados corrompidos.
- **Programação:** editor com realce de sintaxe e números de linha, terminal com abas, histórico e autocompletar, e a linguagem própria **Zy**, que compila para bytecode e roda dentro do sistema (F8 abre o editor, F11 compila e executa).
- **Rede e navegador:** driver virtio-net, pilha TCP/IP própria e navegador que abre HTML local e páginas HTTP.
- **Executáveis Windows (experimental):** carregador PE32+ que já roda um programa de console simples, com uma camada mínima e própria de compatibilidade.
- **Jogo local:** Circuito, com nove fases.

## Desempenho

Medido em máquinas virtuais QEMU.

| Versão | ISO | RAM mínima BIOS | RAM mínima UEFI | Boot BIOS | Boot UEFI |
| --- | --- | --- | --- | --- | --- |
| 0.1 | 8,5 MB | — | — | — | — |
| 0.2 | 678 KiB | 8 MiB (testado) | 64 MiB (testado) | 0,307 s | 2,072 s |
| 0.3 | 518 KiB | 5 MiB | 48 MiB | 0,195 s | 2,231 s |
| 0.3.1 | 390 KiB | 5 MiB | 48 MiB | 0,309 s | 3,615 s |
| 0.4 | 390 KiB | 5 MiB | 48 MiB | 0,327 s | 3,575 s |
| 0.4.1 | 390 KiB | 5 MiB | 48 MiB | 0,373 s | 3,419 s |

Os tempos variam de uma rodada de medição para outra no mesmo QEMU. Compare versões vizinhas medidas juntas.

## Estado atual e limites

O ZyOS Core é experimental. Use em máquina virtual.

- Ainda não foi testado em computadores físicos.
- A tela é desenhada pela CPU, em 1024 × 768, sem aceleração gráfica.
- A multitarefa é cooperativa e ainda não há isolamento de processos nem memória protegida.
- A rede foi testada com HTTP em servidor local. Ainda faltam DNS e HTTPS.
- Ainda não há áudio, Wi‑Fi nem instalador.
- O suporte a programas Windows cobre só um exemplo de console simples. Programas comerciais e aplicativos gráficos ainda não rodam.
- Steam, Proton, Epic Games e jogos comerciais dependem de Linux ou Windows e não rodam no ZyOS Core. League of Legends e Valorant usam um anti-cheat que só funciona no Windows.

## Histórico de versões

- **0.4.1:** nova tela de inicialização com anéis que avançam pelas etapas reais do boot, papel de parede que segue o tema e preservação da imagem pessoal. Preferência salva após reiniciar (F9 e depois P).
- **0.4 · CEZBYTE:** ícones redesenhados com suavização, botão Iniciar com átomo próprio, Explorador transparente, cinco temas, "Desenvolvido por CEZBYTE" em Configurações, desenho de janelas mais rápido e o jogo Circuito. Saíram os apps Livraria, Academia e Estudos.
- **0.3.1:** ISO reduzida de 518 para 390 KiB.
- **0.3 · Cyber Intelligence Edition:** ZyFS persistente, gerenciamento de memória por páginas, multitarefa cooperativa, Explorador, Configurações, editor e linguagem Zy, terminal com abas, carregador de .exe de console, rede TCP/IP própria e navegador.
- **0.2:** primeira interface no estilo Windows, fonte própria Zy Sans, visualizador hexadecimal com CRC32 e carregadores BIOS e UEFI próprios. ISO de 678 KiB.
- **0.1:** primeira versão feita do zero, com kernel em C e Assembly, área de trabalho gráfica, teclado, mouse, terminal e editor de notas.

## Galeria da versão 0.4

[![Menu Iniciar do ZyOS Core 0.4 com o botão de átomo e os aplicativos fixados](docs/galeria/0.4/03-iniciar.png)](docs/galeria/0.4/)

**[Ver as 34 capturas do ZyOS Core 0.4](docs/galeria/0.4/)** · [Explorador](docs/galeria/0.4/#arquivos-e-notas) · [Programação](docs/galeria/0.4/#programação) · [Temas](docs/galeria/0.4/#personalização) · [Jogos](docs/galeria/0.4/#navegador-e-jogos)

## Próximos passos

- Publicar o código-fonte do Core neste repositório, com instruções de build e de teste no QEMU.
- Isolamento de processos e memória protegida.
- Aceleração gráfica e resoluções maiores.
- DNS, HTTPS e um navegador mais completo.

## Protótipo HTML original

O arquivo `ZyOS.html` é o protótipo visual que deu origem ao projeto, feito em HTML, CSS e JavaScript e inspirado na estética do BlackArch Linux. Ele roda no navegador, não é o sistema operacional e não executa ferramentas reais.

O ZyOS é um projeto independente. Não é uma edição oficial do BlackArch, não é afiliado aos seus desenvolvedores e não deve ser confundido com a distribuição BlackArch Linux.

## Autor

Desenvolvido pela **CEZBYTE**, por Zybyte_retr0.

## Licença

Nenhuma licença foi definida até o momento.
