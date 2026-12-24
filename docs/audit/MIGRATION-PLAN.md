# Migração sem perda de dados

Recupere o Core completo com git worktree add --detach ../core-antigo legacy-core-0.4.3. Existe também a branch legacy/zyos-core-0.4.x. O caminho zyos-core permanece intacto para manter os geradores do Web e links históricos. Use make legacy na nova raiz ou os comandos originais na tag. Antes de mudar de sistema, exporte documentos do Web e do ZyFS com as ferramentas antigas. Não formate a mídia que contém a única cópia. Não há migração automática de volumes.
