# Assinatura digital das versões

A assinatura prova que a ISO saiu da CEZBYTE e não foi alterada. A soma SHA-256 sozinha só prova que o arquivo chegou inteiro. As versões até a 1.0.0-alpha.4 não são assinadas. Isto não é Secure Boot, que continua sem suporte validado.

## Conferir uma ISO

Baixe a ISO, o arquivo de mesmo nome terminado em `.asc` e a chave pública `cezbyte-release.asc`. Compare a impressão digital mostrada no segundo comando com a publicada nas notas da versão.

```bash
gpg --import cezbyte-release.asc
```

```bash
gpg --fingerprint "CEZBYTE ZyOS Release"
```

```bash
gpg --verify ZyOS-VERSAO-x86_64.iso.asc ZyOS-VERSAO-x86_64.iso
```

O resultado correto diz "Good signature" ou "Assinatura correta". O aviso de chave não certificada é esperado: ele só informa que você ainda não marcou a chave como confiável. "BAD signature" significa arquivo alterado ou corrompido; não use. Se a ISO vier em partes, confira `SHA256SUMS.txt.asc` antes de juntar e `ISO-SHA256.txt.asc` depois.

## Criar a chave (só o proprietário, uma vez)

A chave secreta nunca entra no repositório, em mensagens ou no job de teste.

1. No seu computador, com GnuPG (no Windows, pelo Git Bash), rode `bash scripts/signing-key.sh`. A pasta `zyos-chave` recebe a chave secreta, o certificado de revogação e a chave pública.
2. No GitHub, abra **Settings → Environments → New environment** e crie `publicacao`. Em **Deployment branches and tags**, permita somente `next/linux` e `main`.
3. No mesmo ambiente, adicione o segredo `ZYOS_SIGNING_KEY` com todo o conteúdo de `SECRETA-nao-compartilhe.asc`.
4. Guarde os dois arquivos `SECRETA-*` em um gerenciador de senhas ou pendrive guardado e apague-os do computador. O arquivo não tem senha: quem o tiver pode assinar em nome da CEZBYTE.
5. Coloque só `cezbyte-release.asc` em `assets/`. A partir daí, uma publicação sem o segredo correto falha antes de criar a versão.

A chave vale três anos. Se vazar, importe `SECRETA-revogacao.asc`, publique a chave revogada e crie outra.

## Como funciona

`linux/sign` roda só no job de publicação, depois dos quatro cenários. Ele assina a ISO inteira, `ISO-SHA256.txt` e `SHA256SUMS.txt`, e confere cada assinatura usando apenas a chave pública. `tests/next/sign.sh` repete o processo com chaves descartáveis e exige recusa de chave errada, chave ausente e arquivo alterado.
