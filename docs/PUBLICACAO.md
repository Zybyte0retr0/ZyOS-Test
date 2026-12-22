> Histórico do Core 0.4.x. Para Linux, veja [build](BUILD.md) e [continuidade](IMPLEMENTATION-STATUS.md).

# Publicação do ZyOS

Sempre que uma alteração for finalizada, incremente a versão em `zyos-core/kernel/core.h`, atualize as medições e os documentos, gere o Web, versionando todos os fontes e arquivos públicos alterados, e envie a revisão ao GitHub. Integre à `main` após os testes. Para incluir uma tabela de desempenho, crie `docs/evidencias/<versão>/release.md` com os resultados medidos e o ambiente de teste. Evite dados locais ou caminhos pessoais.

O fluxo `ZyOS Core e Web` verifica o kernel, duas compilações da ISO, o Chromium e o QEMU com CD e USB em BIOS e UEFI. A etapa de distribuição exige os logs dos dois firmwares associados ao SHA-256 da imagem. O kit é conferido após a compactação e inclui a mesma ISO oferecida separadamente.

Todo push na `main` com versão inédita gera a tag `v<versão>` no commit testado e publica uma **pré-release** após todas as verificações. O push de uma tag compatível também publica a versão. Pull requests, branches de engenharia e disparos manuais só testam. Nunca mova uma tag publicada. Para correções de código, incremente a versão e repita o fluxo. Para recuperar uma falha transitória, reexecute os jobs com falha no GitHub Actions. Confira eventuais rascunhos em Releases antes de repetir a publicação.

Ao concluir, confira a execução em Actions, o commit da tag e os anexos em Releases. Baixe a ISO, o kit QEMU, o ZyOS.html, os relatórios e o SHA256SUMS.txt em uma pasta vazia e execute `sha256sum -c SHA256SUMS.txt`. O arquivo de hashes do repositório, se presente, pode refletir um ambiente de build diferente. Use o manifesto da própria Release para os downloads.
