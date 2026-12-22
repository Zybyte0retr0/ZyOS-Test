> Histórico do Core 0.4.x. Para Linux, veja [build](BUILD.md) e [continuidade](IMPLEMENTATION-STATUS.md).

# Diário de integração · ZyOS / CEZBYTE

## M0 · Recuperação

- Início em `7da1d590d5c171af21a2fc63143b53aeaf52b75d`, também ponta de main no diagnóstico. Trabalho em `engenharia/zyos-core-web-042`. Alterações locais anteriores em README e HTML, 47 arquivos não rastreados do Core e uma árvore histórica parcial da Alpha. Sem stash, outra branch remota, tag, PR, execução ou release na consulta inicial. A revisão Git de partida continha o protótipo, a apresentação e as galerias.
- Recuperação em `30303ff`. O ZIP de fontes da entrega 0.4.1 conferiu byte por byte com os 47 arquivos locais. Todos os 41 insumos conferiram também com o manifesto daquela entrega. `make -j4 -C zyos-core` na extração limpa reproduziu os 399.360 bytes, SHA-256 `8b243b4a07218aa81e48c020ba50d197ec0fead600cf5e7dc70811e56747d8f8`. Não foi necessário substituir o kernel nem os carregadores.
- O HTML local já havia perdido os três módulos, mas ainda simulava salvamento com alerta. O HEAD mantinha os módulos. As duas variantes foram preservadas separadamente antes da integração. Nenhum navegador precisa limpar seus dados.
- Equipe em paralelo sob integração central. A verificou o Web e assumiu os aplicativos. B trata boot e plataforma. C cuida dos alvos e CI. D mantém o gerador Web e o desktop. E faz IndexedDB e documentos. F executa os testes independentes. A integração cobre o ZyFS, aplicativos nativos, contratos entre áreas, documentação, publicação e a prova com novos processos QEMU.
- Próximo marco após a versão e os alvos de compilação entrarem é executar `make setup && make iso`, gerar o HTML e verificar a inicialização. Antes de retomar consulte `git status -sb` e `git log -5 --oneline`. Nenhum artefato de compilação é fonte.

## M1 · Base executável

- Retomada em `c037894`. Entre as sessões a main avançou só no README para `6d2ecf5`. A revisão foi integrada na branch de engenharia em `93f08fa` para manter as informações atualizadas do proprietário. Nenhuma alteração enviada à main.
- Os seis responsáveis reassumiram suas frentes. O teste pendente em BIOS passou, inclusive mouse PS/2, arquivo com acento, nova instância sobre o mesmo disco e modo temporário. O primeiro Web integrado abriu offline em Chromium, em 1024 × 768, 1366 × 768 e 1920 × 1080. Testes completos do perfil continuam em andamento.
- Próximos comandos na revisão nativa são `make setup`, `make iso`, `make test-core`. Para o Web, `make web` e `make test-web`. O teste com navegador instalado pelo Playwright exige um navegador de teste disponível. Nunca reutilize perfis pessoais.

## M2 · Persistência

Na revisão nativa `01dbcd5` em clone limpo, o teste completo terminou com RESULT PASS separadamente em BIOS e UEFI. A captura do arraste UEFI mostra a nota salva com acentos e duas linhas. Uma sessão posterior recuperou o texto. Os resultados prévios de BIOS, falta de espaço, disputa entre abas e IndexedDB bloqueado foram preservados.

O HTML chegou à branch em `7aca159`. O teste de redimensionamento inicialmente clicou no canto arredondado. O ponto de entrada foi corrigido para o centro da alça. A retomada do Chromium passou em todos os casos pendentes, inclusive novo processo, subdiretório HTTP, 500 focos e monitor sem APIs. Os JSONs marcados como preliminares preservam o histórico das tentativas e suas assinaturas.

## M3 · Candidato

A e E entregaram aplicativos e documentos, D integrou o HTML autônomo, B validou boot, memória e diagnóstico, C preparou build e jobs, F conferiu a compilação 0.4.1 e as referências. A integração preservou as implementações de cada frente após a interrupção. A ISO é a do clone de 01dbcd5 e consta no manifesto. O guia do kit foi atualizado após o teste sem alterar os binários.

A automação de 3bfc4c6 recebeu diagnóstico por etapa em b86feff. O kernel e o PE coincidiram, mas a FAT variou entre runners Ubuntu. Em d9fc4c8, o relógio de mtools ficou fixo e o teste da imagem pessoal passou a comparar pixels decodificados, dimensões, ajuste e filtros sem capturar a camada de atalhos. O teste específico passou no Chromium. Acompanhe o resultado remoto em Actions, separado dos testes locais. Para retomar confira git status, git log e gh run list antes de repetir testes.

## 0.4.3 · Boot híbrido e publicação

O MBR e o carregador BIOS estão em zyos-core/boot. O empacotamento em tools/hybrid.py compartilha o PE e a ESP. Consulte [build](../BUILD.md#iso-híbrida) e [evidências](evidencias/0.4.3/). A validação de extração em FAT32 simula o modo ISO UEFI. A interface do Rufus e hardware real permanecem sem teste.

Regra permanente de entrega em [PUBLICACAO.md](PUBLICACAO.md). A cada alteração finalizada, incremente a versão, gere Web e ISO, atualize as medições, faça commit e push. Acompanhe a CI até confirmar a pré-release da main, os quatro downloads e seus hashes. Preserve tags anteriores.
