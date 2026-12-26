# Sessão e desbloqueio

O caminho de autenticação continua em SDDM, PAM, KWallet e KScreenLocker. A conta Live é temporária e sem senha. Testes de desbloqueio protegido exigem instalação. Não configure autologin para medir login.

A atualização dos caches globais acontece na construção. Os nomes nativos usam as mesmas entradas do KDE e não introduzem processos residentes. A compilação adaptativa é acionada pelo usuário. O vídeo opcional fica desligado por padrão. O Doctor só coleta indicadores quando solicitado.

## Protocolo

Em cada imagem use o mesmo disco virtual, CPU, memória, saída gráfica e idioma. Cronometre separadamente do início da VM até o SDDM, do envio da senha até o primeiro comando aceito e do envio de senha no bloqueio até a resposta da sessão já aberta. Faça 20 repetições, registre mediana, p95 e falhas. Não inclua tempo de digitação. Confira `systemd-analyze --user critical-chain`, `systemctl --user --failed` e `zyos doctor --session --performance`. Nunca registre a senha, as teclas ou o conteúdo de janelas particulares.

Em Review, o terminal é medido até criar um marcador no diretório temporário, e o Chromium até o DOM local com JavaScript em processo headless. Há uma captura separada do Chromium gráfico. As janelas já abertas e caches podem afetar as medidas. Não extrapole os tempos para notebooks ou para uma primeira execução a frio.
