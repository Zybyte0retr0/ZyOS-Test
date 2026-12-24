---
name: zy-black-glass
description: Linguagem visual CEZBYTE Black Glass. Use ao decidir cor, material, raio, sombra, espaçamento, ícone, wallpaper ou qualquer aparência do ZyOS.
---

# zy-black-glass

## Escopo
Aparência de todos os componentes do ZyOS, do boot aos aplicativos próprios.

## Contexto
60% Windows 11 (organização), 30% macOS (profundidade), 10% CEZBYTE (preto, amarelo, vermelho). Une as skills `liquid-glass`, `apple-design` e `win-design` ao que o KDE renderiza de verdade.

## Regras técnicas
- Vidro só na camada flutuante: barra, menu, central, popovers. Conteúdo é Zy Solid.
- Um só nível de vidro. Dentro dele, separe com preenchimento, nunca com outro desfoque.
- Amarelo indica ativo, seleção, foco e ação primária. Vermelho só para erro, crítico ou destrutivo.
- Todo valor sai de `tokens.json`. Nenhum hexadecimal solto em QML ou QSS.
- Raio interno = raio externo − recuo.
- O KWin desfoca e satura, mas não refrata. A borda clara é um gradiente. Descreva assim.

## Boas práticas
- Decida a função antes do material. Sem função, sem vidro.
- Verifique sobre fundo branco, preto e amarelo.
- Remova um enfeite antes de entregar.

## Restrições
- Sem ícones, sons, nomes ou papéis de parede da Microsoft ou da Apple.
- Sem glow em elementos inativos, contorno grosso ou gradiente roxo e azul.
- Sem alterar a logo.

## Critérios de aceitação
- Texto com 4,5:1 e limites de controle com 3:1 no pior fundo.
- Cada superfície de vidro responde qual função comunica.
- Capturas sobre fundo claro, escuro e carregado.

## Referências
- `docs/design/DESIGN_SYSTEM.md`
- `.claude/skills/liquid-glass/SKILL.md`
- `.claude/skills/apple-design/SKILL.md`
