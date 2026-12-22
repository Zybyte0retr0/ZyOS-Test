# ZyOS AI Workspace

Abra **AI Workspace** no Developer Center. O painel identifica recursos expostos ao usuário e busca executáveis no PATH. Detectar Vulkan, memória de vídeo ou CUDA não comprova aceleração. O perfil APT `ia` oferece PyTorch e bibliotecas de desenvolvimento ONNX Runtime do Debian, sem garantir GPU. Execute `zyos dev plan ia` para revisar o impacto.

## Codex opcional

Consulte o [guia oficial Linux](https://github.com/openai/codex#quickstart) e os requisitos atuais do [pacote npm](https://www.npmjs.com/package/@openai/codex). Com Node e npm compatíveis, uma instalação por usuário pode ser feita assim, após revisar origem e termos.

```sh
npm view @openai/codex engines
npm install --prefix "$HOME/.local" -g @openai/codex
"$HOME/.local/bin/codex" --version
"$HOME/.local/bin/codex" --help
```

Reabra a sessão com ~/.local/bin no PATH. Selecione uma pasta confiável em Projetos e use **Codex no projeto**. O Konsole inicia o cliente em modo de leitura ou escrita no workspace com aprovações sob demanda. Use autenticação oficial do próprio cliente. A conta pode exigir assinatura ou cobrança. O cliente de IA pode transferir contexto ao provedor. A política de comandos não isola o tráfego do cliente. Não autorize acesso a segredos, rede ou comandos sem revisão. Não use sudo para agentes. Consulte [segurança](https://developers.openai.com/codex/security).

## Ollama opcional

Siga o [guia de instalação Linux](https://github.com/ollama/ollama/blob/main/docs/linux.mdx) para instalar cliente e serviço. Os controles de início e parada pressupõem ollama.service no systemd. As consultas de [modelos e recursos](https://github.com/ollama/ollama/blob/main/docs/cli.mdx) apontam para 127.0.0.1 na porta 11434. Execute `zyos ai status` e `zyos ai list`. Remover modelo exige digitar o nome exato e apaga a cópia local. Antes de baixar um modelo manualmente, consulte a licença, o tamanho, a memória e os requisitos do autor. Não há download automático.

## Limites

O painel não coleta chaves nem autentica por conta própria. Não há cofre de APIs, instalação automática de agentes, seletor de acesso à rede ou integração direta com outros provedores. Não foram testadas autenticação, inferência, remoção de modelos ou integração em GPU. A versão e a ajuda do Codex foram consultadas no ambiente de engenharia. O cliente não vem na imagem.
