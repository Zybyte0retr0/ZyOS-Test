# Retomada Alpha 6

Branch exclusiva `engineering/alpha6-stability`. Checkpoint remoto 71d5fc5, galeria d284094 integrada sem descarte. Recuperados tests/response, tests/next/files.py, workflow e SESSION-PERFORMANCE.md. Install Resume em aa930a9, vídeo em 64e4882. Hardware e identidade em 588722c e 4a36df1.

Execução 51953136742, fonte 65f1c20. Quatro boots Live e galeria aprovados. Artefato 17914781594, 1.955.706.880 bytes, SHA-256 b0bf4c0d89886fc95bc5ccad89c466f2bb3d7c144435cb4014d89b1be9e79fc6. BIOS e UEFI interrompidos em truncate ram.img com Permission denied antes de iniciar a VM. O cp repassava o modo de leitura da mídia. tests/install/prepare-ram cria cópia exclusiva 0600 em pasta 0700 do executor. Verificar com `bash tests/install/test_ram`. Repetir só laboratório com `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=51953136742`. Essa imagem histórica permite testar o laboratório. O ajuste posterior de prévia do vídeo exige nova candidata.

Files6 retoma as medições. Perf6 verifica resposta gráfica. QA6 revisa o piloto e o GRUB. Integração e CI ficam com o coordenador.

Em 344b8f7 passou a regressão 0444 → 0600 e os sete testes do piloto. Execução 52157615965 reutiliza o artefato 17914781594 na matriz de instalação. O download completo de logs por gh encontra restrição no host de resultados. Consultar os eventos públicos em `gh api repos/Zybyte0retr0/ZyOS-Test/check-runs/ID_DO_JOB/annotations --jq '.[].message'`.

Próxima candidata incorpora o ajuste da prévia, captura de desktop antes do terminal e condição de primeira sessão. Files6 concluiu o ensaio com 50 mil itens. QA6 passou nos seis testes de contrato sem discos. Perf6 compilou o ping X11 e testa quadros renderizados com resposta a mensagem. Os resultados integrados dependem das execuções de instalação e response.

A nova imagem é construída em [52158154964](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964) a partir de f641718. Para a rodada prolongada, use `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f cycles=20` depois de a matriz curta passar. O teste adicional usa apenas discos virtuais novos e o mesmo hash da imagem.
