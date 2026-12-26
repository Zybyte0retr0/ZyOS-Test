# Black Glass preservado

A referência é a revisão 42fa648 da Alpha 5. Rode `make theme-check` na raiz. O manifesto tests/next/black-glass.sha256 protege 205 arquivos e o gerador verifica os 83 arquivos produzidos. A revisão da Alpha 6 passou nas duas etapas e no teste Qt de contraste no Debian 13.

O teste Live confere renderização do splash, estilo, transparência do painel, widgets obrigatórios, atalhos e mensagens de erro de QML. Para inspeção, compare as imagens de docs/galeria/1.0.0/alpha6 com a referência usando a mesma resolução e escala. Um hash de fontes não detecta mudanças em drivers, fontes de terceiros ou renderização. Observe em particular o lançador e o painel, as bordas do Dolphin, a opacidade no modo software e a escala de SDDM. Os nomes de aplicativos e o conteúdo de teste podem variar.
