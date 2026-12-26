# Desenvolvimento no ZyOS

Abra **ZyOS Developer Center** pelo menu ou com `zyos-developer` em uma sessão comum. A aplicação Qt 6 usa PySide6 do Debian para compartilhar a pilha do Plasma. O painel chama o CLI em segundo plano. Nenhum daemon próprio ou privilégio permanente é necessário. O botão de diagnóstico inclui uma consulta DNS a deb.debian.org. Um resultado indisponível pode indicar falta de acesso, hardware ou dependência. O código zero de um relatório indica coleta concluída, não certifica o computador.

## Primeiro projeto

1. Abra Projetos, escolha Nova pasta e informe a pasta pai e o nome. Para clonar, informe uma URL HTTPS pública sem credenciais. Escolha apenas repositórios confiáveis. O clone não inicializa submódulos nem instala dependências.
2. Confira os nomes de dependências na raiz. Os manifestos acima de 64 KiB, links simbólicos e subdiretórios não são analisados. As últimas dez pastas ficam nas configurações do usuário.
3. Abra o Konsole na pasta e execute o exemplo. Use o Kate para editar e o Dolphin para consultar arquivos.

```sh
git init
python3 -m venv .venv
.venv/bin/python -c 'print("ZyOS")'
printf '%s\n' '#include <stdio.h>' 'int main(void){puts("ZyOS");}' > hello.c
gcc -Wall hello.c -o hello
./hello
node -e 'console.log(process.version)'
```

Mantenha dependências Python dentro da venv. Não execute scripts de um repositório sem revisá-los. Na sessão Live comum o trabalho se perde ao desligar.

## Perfis e diagnóstico

```sh
zyos help
zyos info
zyos doctor
zyos hardware
zyos drivers
zyos logs
zyos dev list
zyos dev status
zyos dev plan rust
```

Os 16 perfis são listas de pacotes Debian. A simulação consulta os índices APT locais, mostra origens, dependências e estima o espaço instalado dos novos pacotes quando os tamanhos estão disponíveis. Atualize os índices com `sudo apt-get update` se necessário. A seleção depende da arquitetura e dos repositórios do sistema. Em Hardware Manager, revise o painel antes de exportá-lo em arquivo novo. Nomes de rede ou identificadores de dispositivos podem ser sensíveis.

Para alterar pacotes, use os botões ou `zyos dev install rust`, `zyos dev upgrade rust`, `zyos dev remove rust`. O Konsole mostra a transação. A aplicação segue como usuário normal e o sudo executa somente o APT. A remoção inclui pacotes já existentes do perfil e pode afetar outros ambientes. Confira antes de aceitar. Cancele antes da confirmação. Nunca interrompa o dpkg durante uma escrita. Verifique /var/log/apt/history.log, execute `dpkg --audit` e, se houver instalação interrompida, revise `sudo dpkg --configure -a` e `sudo apt-get -f install`. Para atualizar o sistema use `zyos update`. Se qualquer índice do APT falhar, o comando para antes de atualizar os pacotes. Confira a rede, o relógio e os repositórios antes de repetir.

Ao executar `zyos doctor` pelo disco instalado, procure a linha GRUB. Ela informa o modo atual e consulta o pacote de manutenção correspondente (`grub-pc` ou `grub-efi-amd64`). A presença do pacote não comprova que o destino esteja correto. Uma máquina pode usar outro carregador ou iniciar por um modo diferente do usado na instalação. Confira a configuração e faça backup antes de intervir. Na sessão Live o diagnóstico não tira conclusões sobre os discos.

## Verificação independente

Na raiz com python3-pyside6.qtwidgets instalado execute `/usr/bin/python3 apps/tests/test_developer.py`. Exercita CLI, seleção das páginas Qt em modo offscreen, dados de projeto, URLs e recusas de parâmetros. Não instala pacotes nem comprova um clone remoto, autenticação ou abertura de aplicativos em Plasma. O backend pode ser testado separadamente com `/usr/bin/python3 apps/overlay/usr/lib/zyos-dev/backend.py dev status`.
