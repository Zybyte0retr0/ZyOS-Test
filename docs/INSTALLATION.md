# Guia de teste

Use uma VM x86-64 descartável com VGA VirtIO, dois núcleos e 4 GiB como ponto de partida. Em UEFI use OVMF sem Secure Boot. Não há validação de instalação física.

1. Baixe os anexos da mesma versão. Confira SHA256SUMS.txt com sha256sum -c ou compare Get-FileHash no Windows. Se houver partes, guarde todas e os dois manifestos junto a join.sh ou join.ps1. Execute bash join.sh ou .\join.ps1 no PowerShell. Confira ISO-SHA256.txt. Nunca grave uma parte individual.
2. Anexe a ISO como CD ou veja RUFUS.md para DD. O modo Live inicia automaticamente. Pressione Esc nos primeiros quatro segundos do GRUB para ver o menu, inclusive diagnóstico e instalação. Verifique mouse, vídeo, rede e som. Em caso de tela preta, escolha Gráficos seguros. Use a opção de log para diagnóstico.
3. Os arquivos Live comuns desaparecem no desligamento. Para persistência Live experimental use uma partição ext4 separada já preparada, rótulo persistence e arquivo persistence.conf na raiz contendo uma linha / union. Escolha Persistência configurada. Não armazene segredos em mídia sem criptografia.
4. Teste Instalar ZyOS apenas em VM isolada com disco virtual vazio de 32 GiB ou maior. Selecione localidade, teclado e disco. Prefira ext4 e particionamento automático. Revise as alterações antes de confirmar. A operação pode apagar o disco escolhido.
5. Desligue, retire a ISO e inicialize pelo disco. Teste login, crie um arquivo, reinicie e confira o conteúdo. Teste rede e APT antes de confiar no sistema. O ciclo foi validado em discos virtuais BIOS e UEFI. Veja TEST-REPORT.md.
