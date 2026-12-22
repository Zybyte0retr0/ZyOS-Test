# Compatibilidade com executáveis Windows

## O que já funciona na 0.4

No Terminal, use `exe ola.exe`. O exemplo incluído imprime “Ola do PE32+ no ZyOS!”
e encerra com código 0. O mesmo arquivo real, de 1.024 bytes, é compilado por NASM
a partir de [examples/ola.asm](examples/ola.asm). Para testar o caminho de leitura
de um arquivo externo, use o disco fornecido no kit ou crie uma imagem de dados.

```sh
make
python3 tools/disk.py pe.img --exe build/ola.exe
```

Conecte pe.img como IDE primário no lugar do disco de dados. Escolha
**Arquivos → Executáveis → externo.exe** ou digite `exe externo.exe`.
Para verificar outra saída, mude a mensagem em uma cópia do exemplo, monte
com NASM em formato binário plano e crie outra imagem com o argumento --exe.

### Contrato implementado

- O carregador em kernel/pe.c verifica assinaturas MZ/PE, arquitetura AMD64,
  cabeçalho PE32+, subsistema console e intervalos do arquivo e das seções.
  Copia dados das seções para memória zerada e verifica que o ponto de entrada
  esteja na parte copiada de uma seção executável.
- Limites de 4.096 bytes de arquivo, imagem de 32 KiB e até oito seções.
  Um descritor de importações de KERNEL32.dll, no máximo três símbolos por nome.
  São reconhecidos GetStdHandle para stdout, WriteFile síncrono de até 512 bytes
  e ExitProcess. Saída ASCII, com normalização de quebras de linha.
- A execução é interpretada. O subconjunto de instruções x64 cobre o prólogo
  do exemplo, movimentos específicos, endereçamento relativo a RIP, uma forma
  limitada de acesso à pilha, chamadas indiretas pela IAT e encerramento.
  O orçamento é de 128 instruções. O kernel não salta para o código do EXE.
  A implementação lê as seções e os operandos do arquivo. A mensagem não
  é escolhida pelo nome do executável.
- Sem PE32 de 32 bits, CRT completa, DLLs carregáveis, relocação geral, TLS de
  executável, threads, SEH ou chamadas gráficas. O suporte é experimental.
  Um EXE típico de um compilador Windows pode exigir recursos ausentes logo
  na inicialização. Use só programas de teste de origem conhecida.

## Caminho para uma janela gráfica

1. **Isolamento antes de execução nativa.** Separar mapas de páginas do kernel
   e do usuário, implementar exceções, modo de usuário, validação de ponteiros,
   chamadas de sistema, encerramento de tarefas e limites por processo.
   Critério de teste — uma falha de página no processo deixa o desktop utilizável.
2. **Ampliar o carregador.** Verificar sobreposição e permissões das seções,
   relocação DIR64, convenção de chamadas x64, imports e retorno de erros.
   Validar com pequenos programas de console escritos separadamente, incluindo
   arquivos negativos em cada estágio.
3. **Serviços básicos.** Implementar identificadores de processo e objetos,
   conversão UTF-16, alocação e um conjunto pequeno de APIs de arquivos e eventos
   sobre o ZyFS. Manter uma tabela versionada de funções aceitas.
4. **Primeira janela.** Ligar um subconjunto de USER32 à fila de eventos do
   compositor. Registrar uma classe, criar a janela, receber mensagens de teclado,
   pintura e fechamento. Desenhar texto e retângulos com operações básicas de GDI.
   Demonstrar uma janela própria que redesenha ao restaurar e libera recursos ao sair.
5. **Medir antes de ampliar.** Manter exemplos redistribuíveis e testes para cada
   recurso em BIOS e UEFI. Monitorar peso e latência do núcleo. Avaliar módulos
   opcionais para funcionalidades maiores.

Aplicativos comerciais, jogos e frameworks modernos têm dependências adicionais.
O plano não estabelece prazos nem garante compatibilidade com eles.
