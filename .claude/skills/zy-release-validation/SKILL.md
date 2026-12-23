---
name: zy-release-validation
description: Validação de build, ISO, instalação e publicação do ZyOS. Use antes de marcar versão, abrir PR ou publicar.
---

# zy-release-validation

## Escopo
`linux/`, `tests/next`, `.github/workflows/linux.yml` e documentos de lançamento.

## Contexto
A CI monta a ISO e executa quatro cenários (BIOS e UEFI, CD e USB). A publicação só ocorre em `main` ou em `next/linux` com `[preview]`.

## Regras técnicas
- `linux/calamares/check` abre o instalador real e valida a senha no build.
- Instalação completa em disco virtual, BIOS e UEFI, com reinício pelo disco, antes de declarar o instalador pronto.
- SHA-256 conferido no arquivo publicado, não no local.
- Tag publicada nunca muda.
- Regra do proprietário, a cada versão nova: atualizar o repositório inteiro, inclusive o README, com capturas reais, as melhorias da versão e a comparação com as versões anteriores. As capturas de cada versão ficam em `docs/galeria/`.
- O que o GitHub não deixar editar, como notas de uma Release, é informado ao proprietário com o texto pronto.

## Boas práticas
- Leia o registro serial além da captura.
- Declare Implementado, Testado, Parcial, Não testado, Bloqueado ou Planejado.

## Restrições
- Não publique sem autorização explícita.
- Não use disco pessoal em teste.
- Não remova asserção para passar.

## Critérios de aceitação
- Quatro cenários verdes.
- Instalação registrada com data, firmware e resultado.
- Notas sem afirmação não comprovada.

## Referências
- `docs/TEST-REPORT.md`
- `docs/PUBLICACAO.md`
