# ZyOS Core 0.4.2 · resultados locais

A ISO da revisão 01dbcd5 tem 409.600 bytes e SHA-256
`9b0b1325b2c786608eccf97399350c76222531d1074a9eceaa832c9c0a761dd5`.
Compilação limpa idêntica, testes unitários e integração aprovados em QEMU 10.0.13
com BIOS e UEFI, com e sem rede. A interação via PS/2 salvou texto acentuado.
Um novo processo leu a nota do mesmo disco. Sem disco, apareceu o modo temporário.
Mínimos observados de 5 e 48 MiB. Medianas de sete partidas de 0,363 s e 3,419 s.
Os registros abaixo pertencem às versões anteriores.

# ZyOS Core 0.4.1 · testes no QEMU

**Aprovado em BIOS e UEFI.** A recompilação limpa gerou uma ISO idêntica à que passou pelos testes unitários e pelos quatro cenários de integração de `make verify`. Em cada firmware, o QEMU iniciou com rede virtual e também sem placa de rede. Todos os discos de teste eram arquivos de máquinas virtuais.

SHA-256 da ISO de 399.360 bytes

`8b243b4a07218aa81e48c020ba50d197ec0fead600cf5e7dc70811e56747d8f8`

## Partida e papel de parede

- Capturamos por QMP as etapas de plataforma, armazenamento e ambiente pronto nos dois firmwares. Os anéis avançam em 33%, 67% e 100%. A parada da VM para obter cada captura foi usada apenas nessa sessão, separada da medição de desempenho.
- O fundo **Do sistema** mudou de Tactical para Oceano e voltou à aparência esperada depois de alternar entre os dois tipos de papel de parede.
- Com **Minha imagem**, o teste comparou todos os pixels RGB da área de 1024 × 712 acima da barra. A ilustração Horizonte permaneceu idêntica ao trocar o tema, definir a cor `#dd2244`, restaurar a paleta e reiniciar. A cor da barra mudou como esperado. A comparação inclui os ícones e exclui o relógio.
- Os dois firmwares produziram a mesma assinatura SHA-256 dos pixels dessa área, `2b865d85738f83fda43e2193c35d30673a1e3a45c695274534620bd25cf8b322`. A comparação começa após a importação. O importador ajusta o enquadramento da cópia para 512 × 356 e preserva o arquivo de origem.
- O teste também verificou a integridade da região da foto após salvar no ZyFS e a rejeição de uma imagem com CRC inválido em uma cópia descartável.

## Comparação com a 0.4

| Indicador | 0.4 | 0.4.1 | Diferença |
|---|---:|---:|---:|
| ISO | 390 KiB | 390 KiB | 0 |
| RAM mínima observada em BIOS | 5 MiB | 5 MiB | 0 |
| RAM mínima observada em UEFI | 48 MiB | 48 MiB | 0 |
| Boot em SeaBIOS com 8 MiB | 0,359 s | 0,373 s | +14 ms |
| Boot em OVMF com 64 MiB | 3,309 s | 3,419 s | +110 ms |

Executamos sete partidas a frio por versão e firmware, alternando as duas ISOs no mesmo ambiente com QEMU 10.0.13, TCG, VGA padrão, sem disco de dados e sem placa de rede. A tabela traz a mediana desde o lançamento do processo até o marcador `DESKTOP`, incluindo o tempo do firmware. Em cada execução exigimos desligamento normal. Os tempos da 0.4 foram medidos novamente para a comparação e podem diferir dos registros históricos abaixo.

O novo painel desenha três quadros sem atrasos programados. As medianas subiram, mas as faixas dos tempos das duas versões se sobrepõem. A variação entre partidas impede atribuir toda a diferença ao desenho. O buffer da imagem reserva mais 534 KiB de RAM estática. A ilustração fica no disco de dados de 1 MiB e não aumenta a ISO.

A busca do mínimo de RAM usou passos inteiros de 1 MiB. A versão 0.4.1 não concluiu o teste com 4 MiB em BIOS ou 47 MiB em UEFI. Os mínimos medem a chegada à área de trabalho e o desligamento. Para usar o kit com dados persistentes, os lançadores reservam 64 MiB.

## Histórico dos testes da 0.4

SHA-256 da ISO de 399.360 bytes desta entrega

`66289683e75cb2653549b299101d2d22fc4facbc9a816dde8a1e5fc8ae6c970c`

## O que os anexos ajudaram a corrigir

Os registros da Alpha 0.1 identificam o build d4e330a com 69 verificações de
autoteste e cinco em cada firmware. Esses números são da antiga imagem Arch.
O build anterior 6a1d6c7 teve falha de permissões. As cópias dos SHA-256 e os
relatórios antigos permitem cruzar identificadores. As ISOs antigas não vieram
com os anexos, por isso não foram verificadas aqui.

- E-10, E-11 e E-22 motivaram a recompilação em pasta limpa, o registro da ISO e
  dos arquivos de entrada e a exigência de saída normal e de resultado por modo.
  O empacotador rejeita fonte ou ISO alterados após a validação.
- E-23 e offline.log mostraram que o QEMU pode criar uma placa de rede padrão.
  O ensaio sem rede usa `-nic none` e inspeciona o barramento PCI com QMP.
  Também testa a ausência do dispositivo pelo kernel e pela bandeja.
- E-07, E-12, E-13, E-19 e E-26 orientaram a busca por trechos sem acento,
  o redimensionamento pelas laterais e as comparações de pixels após eventos reais.
  A interface continua em 1024 × 768. Não houve teste físico em 1366 × 768.
- A versão independente não usa pacman, sudo, ALSA ou componentes daquela
  distribuição. As mensagens de áudio do hospedeiro nos logs antigos não
  comprovam suporte a som, e o Core continua sem driver de áudio ou Wi-Fi.

## Medições da 0.4

| Indicador | Core 0.3.1 | Core 0.4 |
|---|---:|---:|
| ISO | 390 KiB | 390 KiB |
| RAM mínima observada no BIOS | 5 MiB | 5 MiB |
| RAM mínima observada no UEFI | 48 MiB | 48 MiB |
| Boot BIOS com 8 MiB | 0,338 s | 0,327 s |
| Boot UEFI com 64 MiB | 3,732 s | 3,575 s |

A ISO da 0.2 tinha 678 KiB, com os mesmos mínimos de RAM observados.
A 0.3 tinha 518 KiB. O tamanho atual é 42,5% menor que o da 0.2.
A edição atual mantém os 399.360 bytes da 0.3.1. A área de boot BIOS
cresceu 32 KiB e a reserva de FAT para o executável EFI diminuiu 32 KiB.

As duas imagens da tabela foram comparadas em QEMU 10.0.13 com TCG,
VGA padrão, SeaBIOS ou OVMF x64 de 4 MiB sem Secure Boot, sem disco de dados
e sem rede. Cada tempo é a mediana de sete partidas por ISO em ordem alternada
no mesmo ambiente. A medição começa antes de criar o processo do QEMU, inclui
o firmware e termina no primeiro DESKTOP, com leitura a cada 10 ms. Também exige
desligamento pelo teclado e saída normal. A carga do hospedeiro e o cache variam.
São medidas da VM e incluem o custo do emulador. Consulte compare04.log.

A busca de RAM usa passos inteiros de 1 MiB e limite de 10 s até o desktop,
seguido de desligamento. As duas versões falharam nesse critério com 4 MiB no
BIOS e 47 MiB no UEFI. O valor é a quantidade atribuída à máquina virtual.
O ensaio de RAM (base031.log e measure04.log) é separado do ensaio de tempo
e pode coincidir com outros testes. A versão de referência tem SHA-256
`be4c68115ebfae7afb5bfc8cf1434772657ce86c4278d903f040051a551d1a05`.

## Resposta da interface

Em SeaBIOS com 8 MiB, sem NIC nem disco de dados, o ensaio envia uma tecla
pelo monitor HMP e aguarda a conclusão da cópia de tela, sinalizada por FRAME.
Há um aquecimento e 11 amostras em cada modo. Inclui comunicação com o host e
amostragem em intervalos de aproximadamente 1 ms. Veja redraw04.log.

| Ação | Mediana |
|---|---:|
| Digitar um caractere no editor | 18,0 ms |
| Trocar de filtro no Explorador com vidro automático | 31,9 ms |
| Mesmo teste sem vidro | 18,1 ms |
| Mesmo teste com desfoque por CPU | 38,8 ms |

Essas latências medem interações isoladas, não FPS de jogo nem o tempo até o
monitor físico acender um pixel. O Core usa tela fixa de 1024 × 768. Os ícones
usam suavização e duas resoluções nativas. Há limites de nitidez se o visualizador
ampliar o framebuffer.

## Histórico da comparação anterior

| Indicador | Core 0.3 | Core 0.3.1 |
|---|---:|---:|
| ISO | 518 KiB | 390 KiB |
| RAM mínima observada no BIOS | 5 MiB | 5 MiB |
| RAM mínima observada no UEFI | 48 MiB | 48 MiB |
| Boot BIOS com 8 MiB | 0,352 s | 0,309 s |
| Boot UEFI com 64 MiB | 3,624 s | 3,615 s |

Valores registrados na rodada da 0.3.1, sob outra carga do hospedeiro.
A comparação direta desta entrega é a primeira tabela.

## Testes da imagem entregue

A validação compilou uma cópia limpa dos fontes e comparou o hash da ISO.
O teste unitário com AddressSanitizer e UndefinedBehaviorSanitizer cobriu
páginas de memória, rodízio de tarefas, a linguagem Zy e o subconjunto PE32+.
O arquivo validation.json identifica a imagem testada e o código usado.

O teste de integração usa teclado, mouse, monitor QMP, registros de depuração
e capturas de tela em BIOS (8 MiB) e UEFI (64 MiB). Foram executados os seguintes
cenários em cada firmware.

1. Sem placa, clicar no átomo do Iniciar, buscar Sistema, rejeitar HTTP,
   carregar HTML local, resolver duas fases de Circuito e executar demo.zy.
2. Com virtio-net, abrir página de um servidor HTTP local e verificar a cor CSS.
   Desconectar o cabo virtual, confirmar a recusa, reconectar e obter nova resposta
   HTTP 200. Bloquear o tráfego em Configurações e confirmar nova recusa.
3. Buscar print, ir à linha 3, editar, desfazer, refazer e desfazer. Compilar,
   abrir janelas lado a lado, exibir a prévia, testar histórico e autocompletar,
   executar os EXEs de demonstração, rodar duas tarefas e cancelar uma.
   A divisão por zero é deliberada para verificar tratamento de erros.
4. Salvar texto, editar com o mouse, cancelar e confirmar exclusão. Localizar
   Segurança pela busca, percorrer os cinco temas e os modos de vidro, alterar
   as três cores e a transparência. Conferir Sobre e Jogos. Reiniciar, voltar
   ao perfil personalizado e conferir a cor na tela, a nota, os dados e os
   CRCs dos bancos e da extensão de aparência.
5. Conferir o hover de um botão, arrastar o canto do Explorador e validar a
   nova posição da borda. Maximizar, restaurar e fechar.
6. Danificar os bancos de um disco descartável com a VM desligada. Verificar
   recuperação do banco válido e recusa de dois bancos inválidos, preservando
   os dados. Conferir também disco desconhecido e volume novo.

Em uma execução preliminar anterior à 0.4 houve erro de escrita no disco virtual. O driver
passou a aguardar o estado correto de transferência com limite de tempo pelo
PIT e limite de consultas no boot. Os testes da sessão normal e offline agora
rejeitam qualquer registro de erro de escrita, inclusive se uma gravação posterior
funcionar. Não se assume que o problema foi eliminado em todos os ambientes.

## Verificações complementares

- Na VM BIOS, o teste adicional por mouse abriu o Iniciar, o painel de
  configurações, uma amostra de cor e o ajuste de transparência. O cabeçalho
  gravado confirmou 46%. Restaurar repôs o padrão. Sobre exibiu o painel preto.
- No hospedeiro, o utilitário de fontes consultou a API pública do GitHub e
  montou uma imagem separada. F6 e Enter abriram os quatro endereços e as
  datas no ZyOS. Nenhum pacote do BlackArch foi instalado.
- O teste do lançador de jogos usa comandos simulados. A VM não tem aceleração
  3D. O ambiente bloqueou a consulta aos espelhos do Arch. Não houve instalação
  ou teste de drivers, Steam, Proton, Epic, Lutris, Riot ou WebGPU.
- O JavaScript do protótipo legado passou no `node --check`. O gerador legado de
  ícones produziu os 17 ícones restantes com os aliases esperados.

## Reproduzir

Execute no diretório zyos-core. Substitua o caminho de ISO031 pelo caminho da imagem de referência.

```sh
make kit
ISO031=../ZyOS-Core-0.3.1-x86_64.iso
python3 tools/measure.py "$ISO031"
python3 tools/measure.py
python3 tools/measure.py --compare "$ISO031"
python3 benchmarks/redraw.py
```

Os testes usaram discos virtuais descartáveis. O ensaio HTTP foi local.
Não houve acesso à internet pública pelo Core nem teste em Windows ou equipamento físico.
