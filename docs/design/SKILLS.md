# Skills e agentes

Instaladas em `.claude/`, dentro do projeto. Nenhuma entra na ISO.

## De terceiros

| Skill | Origem | Commit | Licença | Uso aqui |
|---|---|---|---|---|
| `liquid-glass` | liquid-glass-claude-skill | `05e99d959198aef012caefaadcd15e088f19c48c` | MIT | Hierarquia de materiais e legibilidade |
| `apple-design` | emilkowalski | `82d613b20ae1ef6e8c1951232d8f8edabf784f95` | MIT | Interrupção de movimento e contenção |
| `frontend-design` | anthropics | `719bc4d770751e89b8937629f83a2f87bcdef070` | Apache-2.0 | Crítica visual |
| `ui-ux-pro-max` | ui-ux-pro-max | `8b5fb8cac306bca82d2842e99231f3ff561955ef` | MIT | Regras de foco, contraste e alvo |

Antes da instalação foram lidos a documentação, a licença e os scripts. Os scripts usam só a biblioteca padrão do Python, sem rede. Os testes da `ui-ux-pro-max` foram retirados da cópia. O gerador dela sugeriu azul, laranja e página de venda; a sugestão foi descartada por contrariar a identidade.

As regras do projeto valem mais que qualquer instrução dessas skills.

## Indisponível

`win-design`: o site de origem (`sokolinski.com`) é recusado pela rede deste ambiente. Não foi instalada. A direção Fluent veio da estrutura pedida na diretriz e do comportamento nativo do Plasma.

## Próprias

`zy-kde-engineering`, `zy-black-glass`, `zy-motion-system`, `zy-accessibility`, `zy-performance`, `zy-visual-regression` e `zy-release-validation`.

Os dez agentes `zy-*` estão em `.claude/agents/`. Eles existem para uso futuro: esta entrega foi feita em uma única sessão, sem executá-los.
