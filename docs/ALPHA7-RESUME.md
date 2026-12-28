# ZyOS 1.0.0 Alpha 7 · continuidade

Base remota confirmada em 51a63f9 na engineering/alpha6-stability. Main ad90d15. A nova branch engineering/alpha7-motion-performance mantém os dados de referência em docs/evidencias/alpha6 e os [resultados anteriores](ALPHA6-FINAL.md). Antes de editar, make theme-check comprovou 205 arquivos protegidos e 83 gerados. Sem KVM local. Usar Actions para instalação em discos descartáveis.

Próximo passo após a fundação é integrar a importação e o editor ao plugin Plasma, preservando as configurações anteriores. Para conferir o ponto enviado, use git log -5 --oneline e git ls-remote origin refs/heads/engineering/alpha7-motion-performance. A versão da ISO será conferida no fluxo linux.yml.

## Foundation 7205790 enviado

O anexo reenviado é idêntico ao primeiro, SHA-256 82099bef312633533cc173f999ab82424d05af504c6e274d36dfc221d085a9a2. Frentes import7, editor7 e hardware7 retomadas. Integração, reprodução, laboratório e publicação são coordenados na branch nova. Cinco cenários próprios são gerados em scripts/motion-originals.py e distribuídos com cartazes estáticos. A importação JPEG da Alpha 6 continua disponível ao laboratório. A regra de legibilidade do instalador atua apenas na legenda de partições durante a configuração da imagem. Confirmar na captura real.

## Mídia e diagnóstico

7a32d65 enviado. O backend local usa ffprobe/ffmpeg isolados e mantém a mídia original intacta. Oito testes reais de mídia passaram (inclusive 4K curto e 513 MiB esparsos). Sem WebP animado. Doctor tem novos diagnósticos de energia, Motion e vídeo, com 14 testes locais aprovados. Próxima etapa é validar o plugin com o editor e o KScreenLocker sem mudar autenticação. Nenhum hardware físico testado.
