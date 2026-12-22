# Validação do ZyOS 0.4.2

A revisão nativa [01dbcd5](https://github.com/Zybyte0retr0/ZyOS-Test/commit/01dbcd55e13e3a9fe40684cc32e28168d06b2840) veio de uma cópia Git limpa, sem arquivos do diretório de build. Os testes usam somente volumes sintéticos em VMs. O diretório [evidencias/0.4.2](evidencias/0.4.2/) reúne parâmetros, saída dos testes e assinaturas. As [capturas](galeria/0.4.2/) são telas reais.

## Reprodução

Na raiz, execute `make setup && make iso && make inspect && make test-core`. O build verifica o catálogo El Torito, a tabela BIOS e os bytes do kernel a partir de +2048, extrai o BOOTX64.EFI e compara com o PE32+ compilado. O teste de empacotamento corrompe cinco cópias descartáveis e verifica a rejeição. A suíte usa TCG, SeaBIOS e OVMF 4M, VGA padrão, PS/2 e QMP. A cada sessão UEFI usa variáveis privadas. O limite de espera por evento é 45 s no ensaio de persistência. Uma falta de entrada ou exceção termina com diagnóstico.

| Caso | Resultado local | Evidência |
|---|---|---|
| REP-01/02 e ISO-01 | APROVADO | [Ferramentas](evidencias/0.4.2/setup.txt), [insumos e rebuild](evidencias/0.4.2/validation.json), [catálogo](evidencias/0.4.2/ElTorito.txt), [hashes](evidencias/0.4.2/build.json). Duas compilações idênticas neste ambiente |
| ISO-02/03 e CORE-01 | APROVADO | [BIOS](evidencias/0.4.2/BIOS/), [UEFI](evidencias/0.4.2/UEFI/). COM1 e debugcon, teclado, mouse, arraste e texto acentuado |
| CORE-02/03 | APROVADO | [Sessões](evidencias/0.4.2/test-core.txt). Dois processos sobre o mesmo ZyFS e um terceiro sem disco por firmware. Exportação TXT, leitura, renomeação e exclusão confirmada |
| Integração Core | APROVADO | [Eventos](evidencias/0.4.2/integration.txt) e [unitários](evidencias/0.4.2/unit.txt). Com e sem placa, recuperação de banco, foto e energia |
| REM-01/02, WEB-01, UI-01 e APP-01 Web | APROVADO | Primeira passagem Chromium no candidato visual, nove apps pela grade e pesquisa, chaves legadas inativas. A interface usa fonte local, o monitor identifica o navegador e a barra mede 56 px em 1024 × 768 |
| WEB-02 a 05, WEB-07, UI-02/03, APP-02 e MON-01 | APROVADO | [Retomada Chromium](evidencias/0.4.2/chromium-retomada.json). O clique de teste no canto arredondado falhou na primeira passagem. Corrigido para o centro da alça. 500 trocas de foco, sem erros no console, origem HTTP separada, dois processos locais sobre o mesmo perfil |
| WEB-06 e dados | APROVADO | tests/web-docs.py, testes anteriores de quota, concorrência, UTF-8, seis rejeições de imagem, exclusão e preservação do banco. tests/web-apps.py cobre os complementos |
| Firefox ESR | APROVADO | [Recarga no candidato preliminar](evidencias/0.4.2/firefox-preliminar.json), antes dos últimos ajustes de estilo. Persistência entre processos verificada em Chromium |
| VirtualBox, hardware físico e Secure Boot | NÃO EXECUTADO | Alvo de validação limitado ao QEMU |

A prova final da ISO após a correção do RTC passou no UEFI com arraste e reabertura, inclusive a comparação de pixels. O timeout de arraste ocorreu em imagem intermediária. Os avisos do Inkscape sobre objetos GTK no hospedeiro não impediram a geração dos recursos nem a reprodução binária.

## Medições

| Métrica | 0.4.1 | 0.4.2 |
|---|---:|---:|
| ISO | 399.360 bytes | 409.600 bytes |
| RAM BIOS | 5 MiB | 5 MiB |
| RAM UEFI | 48 MiB | 48 MiB |
| Boot BIOS com 8 MiB | 0,310 s | 0,363 s |
| Boot UEFI com 64 MiB | 3,467 s | 3,419 s |

Medição com QEMU 10.0.13 TCG, sem volume ou placa de rede. No diretório zyos-core, execute `python3 tools/measure.py` e `python3 tools/measure.py --compare caminho/antiga.iso`. Foram sete partidas por versão e firmware em ordem alternada, do lançamento do processo ao desktop, com desligamento confirmado. O mínimo é o menor valor inteiro observado. A VM de 4 MiB e a de 47 MiB falharam nos respectivos modos. [Tempos individuais](evidencias/0.4.2/tempos.txt) e [RAM](evidencias/0.4.2/ram.txt).

A área FAT do boot EFI cresceu de 320 para 340 setores de 512 bytes para comportar o binário ampliado. O acréscimo de 10 KiB na ISO cobre essa área. As medianas variaram +53 ms no BIOS e −48 ms no UEFI. A dispersão das amostras não permite atribuir essa variação a uma rotina específica.

Veja [validação Web](VALIDACAO-WEB.md), [continuidade](CONTINUIDADE.md) e as [execuções no GitHub](https://github.com/Zybyte0retr0/ZyOS-Test/actions/workflows/zyos.yml). O resultado local não implica aprovação da automação remota.
