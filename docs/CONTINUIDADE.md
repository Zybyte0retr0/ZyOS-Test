# Diário de integração · ZyOS / CEZBYTE

## M0 · Recuperação

- Início em `7da1d590d5c171af21a2fc63143b53aeaf52b75d`, também ponta de main no diagnóstico. Trabalho em `engenharia/zyos-core-web-042`. Alterações locais anteriores em README e HTML, 47 arquivos não rastreados do Core e uma árvore histórica parcial da Alpha. Sem stash, outra branch remota, tag, PR, execução ou release na consulta inicial. A revisão Git de partida continha o protótipo, a apresentação e as galerias.
- Recuperação em `30303ff`. O ZIP de fontes da entrega 0.4.1 conferiu byte por byte com os 47 arquivos locais. Todos os 41 insumos conferiram também com o manifesto daquela entrega. `make -j4 -C zyos-core` na extração limpa reproduziu os 399.360 bytes, SHA-256 `8b243b4a07218aa81e48c020ba50d197ec0fead600cf5e7dc70811e56747d8f8`. Não foi necessário substituir o kernel nem os carregadores.
- O HTML local já havia perdido os três módulos, mas ainda simulava salvamento com alerta. O HEAD mantinha os módulos. As duas variantes foram preservadas separadamente antes da integração. Nenhum navegador precisa limpar seus dados.
- Equipe em paralelo sob integração central. A verificou o Web e assumiu os aplicativos. B trata boot e plataforma. C cuida dos alvos e CI. D mantém o gerador Web e o desktop. E faz IndexedDB e documentos. F executa os testes independentes. A integração cobre o ZyFS, aplicativos nativos, contratos entre áreas, documentação, publicação e a prova com novos processos QEMU.
- Próximo marco após a versão e os alvos de compilação entrarem é executar `make setup && make iso`, gerar o HTML e verificar a inicialização. Antes de retomar consulte `git status -sb` e `git log -5 --oneline`. Nenhum artefato de compilação é fonte.
