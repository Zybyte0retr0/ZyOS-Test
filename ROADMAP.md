> Histórico do Core 0.4.x. Para Linux, veja [build](docs/BUILD.md) e [continuidade](docs/IMPLEMENTATION-STATUS.md).

# Próximas verificações

1. Ampliar a cobertura de falhas de disco. Injetar erro ATA durante cada FLUSH, reabrir a VM e verificar recuperação da última geração confirmada.
2. Ampliar o ZyFS sem perder volumes antigos. Exigir migração com cópia, mais de 12 itens e nomes repetidos em pastas distintas.
3. Separar processos e proteger memória antes de aceitar programas não confiáveis. Testar a continuidade da sessão após falha isolada.
4. Ampliar modos de vídeo com o mesmo orçamento de memória medido por firmware. Comparar nitidez, recortes e eventos de entrada em três tamanhos.
5. Rever DNS, HTTPS e áudio com testes próprios antes de anunciar suporte. Manter os limites de compatibilidade de aplicativos explícitos.
