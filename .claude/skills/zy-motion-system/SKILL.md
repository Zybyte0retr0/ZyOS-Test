---
name: zy-motion-system
description: Movimento do ZyOS. Use ao criar ou revisar animações QML, efeitos do KWin, transições do Plasma ou a opção de reduzir movimento.
---

# zy-motion-system

## Escopo
Animações dos plasmoides próprios, durações do KWin e `AnimationDurationFactor`.

## Contexto
Durações em `tokens.json`, grupo `motion`. O Plasma multiplica as próprias durações por `AnimationDurationFactor`, usado em `Kirigami.Units`.

## Regras técnicas
- Retorno ao toque na pressão, não na soltura.
- Entrada com desaceleração (`OutCubic`), saída mais curta que a entrada.
- Anime só `opacity`, `scale` e `x`/`y`. Nunca largura, altura ou raio do desfoque.
- Use `Kirigami.Units.shortDuration` e afins, ou multiplique pelo fator. Fator 0 tem de zerar o movimento.
- Origem no elemento que abriu a superfície.

## Boas práticas
- Uma animação por ação.
- Sem ultrapassar o alvo, salvo em gesto com velocidade.
- Interrompa a partir do valor atual com `Behavior`.

## Restrições
- Sem animação em repouso.
- Não bloqueie a entrada durante a transição.

## Critérios de aceitação
- Faixas da seção de movimento respeitadas.
- Com movimento reduzido, tudo funciona e nada se desloca.

## Referências
- `docs/design/DESIGN_SYSTEM.md`
- `.claude/skills/apple-design/SKILL.md`
- https://develop.kde.org/docs/plasma/widget/properties/
