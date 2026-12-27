# Retomada Alpha 6

Branch exclusiva `engineering/alpha6-stability`. Checkpoint remoto 71d5fc5, galeria d284094 integrada sem descarte. Recuperados tests/response, tests/next/files.py, workflow e SESSION-PERFORMANCE.md. Install Resume em aa930a9, vídeo em 64e4882. Hardware e identidade em 588722c e 4a36df1.

Execução 51953136742, fonte 65f1c20. Quatro boots Live e galeria aprovados. Artefato 17914781594, 1.955.706.880 bytes, SHA-256 b0bf4c0d89886fc95bc5ccad89c466f2bb3d7c144435cb4014d89b1be9e79fc6. BIOS e UEFI interrompidos em truncate ram.img com Permission denied antes de iniciar a VM. O cp repassava o modo de leitura da mídia. tests/install/prepare-ram cria cópia exclusiva 0600 em pasta 0700 do executor. Verificar com `bash tests/install/test_ram`. Repetir só laboratório com `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=51953136742`. Essa imagem histórica permite testar o laboratório. O ajuste posterior de prévia do vídeo exige nova candidata.

Files6 retoma as medições. Perf6 verifica resposta gráfica. QA6 revisa o piloto e o GRUB. Integração e CI ficam com o coordenador.
