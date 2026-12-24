---
name: zy-performance
description: Desempenho do ZyOS e perfis Ultra, Balanceado e Performance. Use ao medir recursos, alterar desfoque, animações ou serviços da sessão.
---

# zy-performance

## Escopo
`zyos-visual`, configuração do KWin e consumo da sessão.

## Contexto
O perfil é escolhido pelo renderizador informado pelo KWin. Renderização por software ou modo seguro forçam Performance.

## Regras técnicas
- Meça antes e depois no mesmo ambiente e registre o ambiente.
- Memória por PSS (`smaps_rollup`), não por RSS somado.
- No máximo 3 superfícies com desfoque visíveis ao mesmo tempo.
- Nenhum temporizador ativo com a superfície fechada.

## Boas práticas
- Repita 3 vezes e use a mediana.
- Em VM sem GPU, meça memória e tempo de processador, não quadros por segundo.

## Restrições
- Não apresente meta como resultado.
- Não extrapole VM para hardware físico.

## Critérios de aceitação
- Tabela com valor, unidade, método e ambiente em `docs/design/PERFORMANCE.md`.
- Perfil volta ao anterior sem resíduos.

## Referências
- https://docs.kernel.org/filesystems/proc.html
- `docs/design/DESIGN_SYSTEM.md`
