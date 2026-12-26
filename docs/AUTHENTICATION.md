# Autenticação e acesso administrativo

A configuração da Debian usada pelo Calamares tem `setRootPassword: false` e inclui o primeiro usuário no grupo `sudo`. O sistema Live restringe a administração. O instalador é a exceção explícita do Polkit. Não há senha universal. Em uma instalação nova, a conta root normalmente continua bloqueada.

- `su` e `su -` pedem a senha da conta de destino, por padrão root. Com root bloqueado, digitar a senha de usuário produz falha de autenticação.
- Para administrar o sistema instalado, use `sudo -v` e a senha da sua própria conta autorizada. Teste `sudo whoami`. Para abrir um shell administrativo, use `sudo -i` e saia com `exit`.
- `zyos doctor --auth` consulta a política disponível sem solicitar senha. Para confirmar o estado real, rode `sudo passwd -S root`. L indica bloqueio, P indica senha definida e NP indica ausência de senha. A saída não comprova que as demais condições PAM foram atendidas.
- Se houver necessidade de usar `su -`, o administrador pode decidir ativar a autenticação direta de root com `sudo passwd root`. Isso amplia o acesso privilegiado. Escolha uma senha independente. Antes de bloquear novamente com `sudo passwd -l root`, confirme que há outra conta com sudo funcional.
- Se sudo também falhar, confira layout ABNT2, Caps Lock, expiração com `chage -l "$USER"` e permissões com `sudo -l`. Não exponha senhas ou arquivos de credenciais. Não modifique PAM para reduzir latência.

Uma falha relatada em um notebook não permite determinar o estado atual da conta nesse computador. Login por SDDM, desbloqueio via KScreenLocker, retorno da suspensão e autenticação em terminal precisam de medições separadas.
