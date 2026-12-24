---
name: zy-visual-regression
description: Capturas reais e comparação visual do ZyOS. Use ao registrar antes e depois, validar resoluções e escalas ou revisar aparência.
---

# zy-visual-regression

## Escopo
Capturas em `docs/design/screenshots` e evidências da CI.

## Contexto
As capturas saem de uma sessão Plasma real, em laboratório ou VM. As de lançamento saem da ISO.

## Regras técnicas
- Nunca edite uma captura para simular efeito.
- Registre resolução, escala, renderizador e perfil de cada uma.
- Olhe a imagem em tamanho real antes de aprovar.
- Compare com o mesmo conteúdo e o mesmo tamanho.

## Boas práticas
- Cubra 1280×800, 1366×768, 1920×1080, 2560×1440 e 3840×2160.
- Cubra 100, 125, 150 e 200%.

## Restrições
- Não publique captura com dado pessoal.
- Diferença de pixels não substitui inspeção.

## Critérios de aceitação
- Nenhum texto cortado, sobreposto ou fora da tela.
- Conjunto antes e depois completo ou lacuna declarada.

## Referências
- `tests/next/boot.py`
- `docs/TEST-REPORT.md`
