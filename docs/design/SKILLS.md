# Skills e agentes

Instaladas em `.claude/`, dentro do projeto. Nenhuma entra na ISO.

## De terceiros

| Skill | Origem | Commit | Licença | Uso aqui |
|---|---|---|---|---|
| `liquid-glass` | liquid-glass-claude-skill | `05e99d959198aef012caefaadcd15e088f19c48c` | MIT | Hierarquia de materiais e legibilidade |
| `apple-design` | emilkowalski | `82d613b20ae1ef6e8c1951232d8f8edabf784f95` | MIT | Interrupção de movimento e contenção |
| `frontend-design` | anthropics | `719bc4d770751e89b8937629f83a2f87bcdef070` | Apache-2.0 | Crítica visual |
| `ui-ux-pro-max` | ui-ux-pro-max | `8b5fb8cac306bca82d2842e99231f3ff561955ef` | MIT | Regras de foco, contraste e alvo |
| `win-design` | MinnThikeTunn/Phan-Tee, por `sokolinski.com` | pacote SHA-256 `f62b79e4b407b3eee8f855cd4f2973fff37c8df04338fdb05147c9d68969af4d` | MIT | Espaçamento, raios e materiais Fluent |

Antes da instalação foram lidos a documentação, a licença e os scripts. Os scripts usam só a biblioteca padrão do Python, sem rede. Os testes da `ui-ux-pro-max` foram retirados da cópia. O gerador dela sugeriu azul, laranja e página de venda; a sugestão foi descartada por contrariar a identidade.

As regras do projeto valem mais que qualquer instrução dessas skills.

`win-design` foi instalada depois das outras, sem scripts e sem o arquivo de interface da OpenAI. Ela trata de WinUI 3 e XAML. Aqui valem a grade de 4 e 8 px, o raio de 8 px nos controles e o uso de Mica e Acrylic. As partes de XAML, Segoe e cor de destaque do Windows não se aplicam.

## Próprias

`zy-kde-engineering`, `zy-black-glass`, `zy-motion-system`, `zy-accessibility`, `zy-performance`, `zy-visual-regression` e `zy-release-validation`.

Os dez agentes `zy-*` estão em `.claude/agents/`. Eles existem para uso futuro: esta entrega foi feita em uma única sessão, sem executá-los.
