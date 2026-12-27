# Autenticação e acesso administrativo

A configuração da Debian usada pelo Calamares tem `setRootPassword: false` e inclui o primeiro usuário no grupo `sudo`. O sistema Live restringe a administração. O instalador é a exceção explícita do Polkit. Não há senha universal. Em uma instalação nova, a conta root normalmente continua bloqueada.

- `su` e `su -` pedem a senha da conta de destino, por padrão root. Com root bloqueado, digitar a senha de usuário produz falha de autenticação.
- Para administrar o sistema instalado, use `sudo -v` e a senha da sua própria conta autorizada. Teste `sudo whoami`. Para abrir um shell administrativo, use `sudo -i` e saia com `exit`.
- `zyos doctor --auth` consulta a política disponível sem solicitar senha. Para confirmar o estado real, rode `sudo passwd -S root`. L indica bloqueio, P indica senha definida e NP indica ausência de senha. A saída não comprova que as demais condições PAM foram atendidas.
- Se houver necessidade de usar `su -`, o administrador pode decidir ativar a autenticação direta de root com `sudo passwd root`. Isso amplia o acesso privilegiado. Escolha uma senha independente. Antes de bloquear novamente com `sudo passwd -l root`, confirme que há outra conta com sudo funcional.
- Se sudo também falhar, confira layout ABNT2, Caps Lock, expiração com `chage -l "$USER"` e permissões com `sudo -l`. Não exponha senhas ou arquivos de credenciais. Não modifique PAM para reduzir latência.

Uma falha relatada em um notebook não permite determinar o estado atual da conta nesse computador. Login por SDDM, desbloqueio via KScreenLocker, retorno da suspensão e autenticação em terminal precisam de medições separadas.

## Teclado no laboratório Alpha 6

O instalador da candidata registrou o layout brasileiro e o modelo genérico de 105 teclas. O seletor do piloto solicita abnt2 somente se ele é enumerado como modelo físico pelo Calamares. No ambiente Debian de referência, xkb-data 2.42-1 não lista abnt2 como modelo separado no catálogo evdev. No arquivo symbols/br o layout já define a tecla adicional AB11. Isso explica por que é possível haver um mapa brasileiro com um modelo genérico.

Em `python3 tests/install/test_layout.py`, libxkbcommon 1.7.0-2 compilou os mapas br com os pedidos pc105 e abnt2. Nos dois mapas AB11 gerou /, ? e ° nos três primeiros níveis, AC10 gerou ç e Ç, e as duas primeiras teclas numéricas mantiveram seus símbolos com Shift. O teste não envia caracteres ao sistema. A comprovação elétrica da tecla, o código recebido no notebook e a digitação com um teclado físico continuam pendentes.
