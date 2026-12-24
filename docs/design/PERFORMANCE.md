# Desempenho

Somente valores medidos. O que falta está dito no fim.

## Memória e processador em repouso

Sessão Plasma 6.3.4 de laboratório, 1280×800, sem aceleração de vídeo, desktop vazio. PSS mediano de três leituras em 10 s, com duas máquinas virtuais ativas em todas as medições.

| Medida | Alpha 2 | Performance | Ultra |
|---|---|---|---|
| PSS total da sessão | 645,5 MiB | 642,1 MiB | 642,8 MiB |
| `plasmashell` | 320,2 MiB | 321,0 MiB | 320,8 MiB |
| `kwin_wayland` | 46,3 MiB | 48,3 MiB | 48,6 MiB |
| CPU em 10 s, maior processo | 0,02 s | 0,01 s | 0,02 s |

As diferenças cabem na variação entre execuções. Depois de abrir uma vez o menu e a central, o `plasmashell` passou de 320,3 para 399,7 MiB (+79 MiB), porque o Plasma mantém os dois prontos. Não foi medido o acréscimo equivalente do Kickoff.

## Não medido

- Custo de vídeo do desfoque, quadros por segundo, ritmo de quadros e latência. O laboratório compõe por software e nem sequer desfoca. Exige máquina física com aceleração.
- Tempo de boot em hardware real.
- Consumo de bateria.
