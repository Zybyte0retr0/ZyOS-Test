---
name: zy-accessibility
description: Acessibilidade do ZyOS segundo WCAG 2.2 AA. Use ao criar ou revisar qualquer controle, cor, foco, texto ou tamanho de alvo.
---

# zy-accessibility

## Escopo
Plasmoides, janelas próprias, tema, instalador e modo de alto contraste.

## Contexto
Leitor de tela Orca via AT-SPI. O Qt expõe `Accessible.*` em QML e `setAccessibleName` em widgets.

## Regras técnicas
- Todo controle tem nome acessível, papel e estado.
- Tab percorre tudo, setas dentro de listas e grades, Esc fecha.
- Foco visível de 2 px com 3:1.
- Alvo mínimo de 24×24 px (WCAG 2.5.8), 32 px nos controles próprios.
- Cor nunca é o único sinal: acompanhe com texto, forma ou posição.

## Boas práticas
- Teste primeiro sem mouse.
- Texto em pontos, para acompanhar a escala.

## Restrições
- Não remova o contorno de foco.
- Não use texto abaixo de 9 pt.

## Critérios de aceitação
- `desktop/test.py` mede o contraste composto.
- Fluxos do menu e da central completos por teclado.
- Alto contraste sem transparência.

## Referências
- https://www.w3.org/TR/WCAG22/
- https://doc.qt.io/qt-6/accessible-qtquick.html
