# Zyrchives na Alpha 6

**Testado localmente** em contêiner Debian 13.8 x86_64, kernel 6.18.64, OverlayFS,
Python 3.13.5, Dolphin 25.04.3 e KIO 6.13.0. Usuário sem privilégios,
`HOME` temporário, barramento D-Bus privado e Qt `offscreen`. Cada caso usa
arquivos de texto pequenos recém-criados. O cache do kernel permanece ativo.

## Reprodução

Execute com Python 3.11 ou superior. O modo KDE também usa PyQt6, Dolphin,
`dbus-daemon`, `kioclient`, `ktrash6` e os plugins de miniaturas do KIO.

```sh
python3 tests/next/files.py --repeats 10 > arquivos.jsonl
python3 tests/next/files.py --kde --repeats 10 > arquivos-kde.jsonl
```

O JSONL inclui as amostras e o resumo por tamanho. Cada par na tabela
representa a primeira medição da pasta e a mediana das dez repetições, em ms.
O perfil KDE é compartilhado entre os quatro tamanhos. Cada abertura cria
um novo processo. Apenas a primeira abertura de 100 itens começa com perfil novo.

| Itens | Listagem sem KDE | Listagem no ensaio KDE | Primeira seleção no Dolphin | Seleção completa no Dolphin |
|---:|---:|---:|---:|---:|
| 100 | 0,36 / 0,18 | 0,45 / 0,15 | 1.411,95 / 453,72 | 1.419,28 / 463,25 |
| 1.000 | 3,20 / 2,82 | 17,61 / 4,35 | 637,32 / 526,78 | 641,26 / 532,01 |
| 10.000 | 31,75 / 37,88 | 68,42 / 52,84 | 1.246,48 / 819,95 | 1.282,20 / 843,73 |
| 50.000 | 247,22 / 225,40 | 269,39 / 337,25 | 4.541,08 / 3.855,55 | 9.607,99 / 3.913,42 |

As duas listagens medem `scandir`, `stat` e ordenação em Python antes de abrir
o Dolphin. A seleção mede desde o lançamento até o Dolphin confirmar via D-Bus
a pasta aberta e a contagem dos itens copiados para a área de transferência.
A primeira seleção exige ao menos um item. A completa exige todos os itens
e a ação de interromper desabilitada. O tempo inclui as interações de seleção
e cópia de URLs, sem transferência de conteúdo entre pastas.

A variação aumenta na pasta de 50 mil itens. Mesmo nas repetições, a seleção
completa chegou a 9.192,08 ms e uma chamada D-Bus levou 1.358,74 ms.
A mediana do RSS do Dolphin foi 199,08 MiB e a do tempo de CPU, 5.295 ms.
Para investigar a demora em sessão Plasma, medir separadamente o desenho da
pasta, a seleção de todos os itens e a exportação das URLs no portal.

## Verificações

- Em cada modo, a cópia dos 61.100 arquivos preservou nomes e SHA-256.
  Em cada tamanho, um arquivo passou por renomeação, movimentação, ZIP,
  extração e exclusão do exemplar movido. Originais e cópias foram reconferidos.
- O Dolphin realizou cópia, recorte, colagem e retorno pelo histórico.
  O KIO duplicou um arquivo, preservou o destino de uma cópia em conflito
  e restaurou o conteúdo da lixeira com o mesmo SHA-256.
- O teste anterior terminou em `TimeoutError` ao criar a primeira miniatura.
  O ensaio agora prepara `~/.cache/thumbnails` no perfil descartável.
  O KIO gerou a prévia de um PNG de 4.096 × 2.048 e, na reabertura,
  gerou a de um segundo PNG sem alterar o hash ou a data da primeira.
  O cache não continha prévias válidas para o PNG danificado ou o arquivo
  parcial. A mudança afeta apenas o ensaio.

## Verificações complementares fora da matriz

- Em perfil temporário separado, o Baloo 6.13 iniciou em `Idle (Powersave)`.
  A indexação explícita por `balooctl6 index` de 100 textos levou 158 ms,
  incluindo o cliente. O índice chegou a 100 KiB, com zero falhas.
  `baloosearch6` devolveu os mesmos 100 caminhos por nome e por conteúdo,
  99 por conteúdo após remover uma entrada com `balooctl6 clear` e 100
  após reindexá-la. A indexação automática em segundo plano continua pendente.
- O teste `linux/check-identity` passou sobre os lançadores do Debian em
  diretório temporário, com duas atualizações. O nome Zyrchives mantém
  o ID `org.kde.dolphin.desktop`, o ícone, as ações, o comando e o tipo
  `inode/directory` usado por `mimeapps.list`. Uma cópia temporária do
  comando `zyrchives` executou `/usr/bin/dolphin` e abriu a pasta
  `Música e fotos`, onde foi possível selecionar os dez arquivos.

## Limites

O contêiner registrou falhas do portal de documentos por falta de FUSE e
avisos do UDisks2 sem barramento do sistema. A transferência local foi
verificada. A exportação pelo portal e o acesso a mídias removíveis seguem
pendentes. O modo `offscreen` não comprova renderização na tela, identidade
visual do painel e menu, desempenho em disco mecânico nem diferenças entre
as Alphas 5 e 6. Nenhuma preferência do usuário ou do tema foi alterada.
