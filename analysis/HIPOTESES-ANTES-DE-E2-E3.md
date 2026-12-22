# Pre-mortem e predicoes registradas ANTES de E1-E3 (2026-11-21 22:48)

Ja medido antes deste registro (E4, 20 replicas por braco, sem fila: nucleos = 100000): p99 baseline 1740,1 ms (com fila: 1740,06); p99 proposto 1551,5 ms (com fila: 1576,04). Ramos (sem fila): baseline borda 1532,5 / nuvem 1841,1; proposto borda 1554,1 / nuvem 1384,7.

## Tese candidata (proposta, nao decidida)
O p99 da malha nao e insensivel a contingencia por saturacao da borda. Ele e o quantil de uma mistura de dois ramos; (i) esta preso entre os p99 dos dois ramos (sanduiche), de modo que a "insensibilidade" e consequencia de os dois p99 serem proximos, nao de fila; (ii) a sensibilidade exata e (F_borda(Q) - F_nuvem(Q)) / f_mistura(Q), nao a diferenca dos p99; (iii) no simulador a fila e desprezivel (contrafactual sem fila), logo "saturacao" nao e o mecanismo.

## O que derruba a tese (pre-mortem)
1. A utilizacao medida no simulador pode ser alta (perto de 0,96) e a fila importar em outras metricas. Teste: rho (monitor do Salabim) e contrafactual sem fila em E1/E4.
2. O contrafactual sem fila altera a ordem dos eventos e portanto a sequencia aleatoria. Mitigacao: comparar medias de 20-100 replicas, nao replica a replica.
3. A forca de p_fb por Bernoulli (E2) difere do portao por entropia do proposto; conclusoes valem para o simulador, nao para o portao real (limitacao).
4. O ramo de nuvem do simulador nao tem fila nem nucleo ocupado: a "nuvem" e so atraso. O efeito de alivio da borda e artefato do modelo.
5. A tese pode ser trivial (sanduiche e matematica elementar). Defesa: o ponto e que a Conjectura e a Equacao B.2 do relatorio original se apoiam num limite que nao e limite; o valor esta na medicao e no teste de falseamento.
6. Se E3 mostrar que sob carga proxima de 1 o p99 continua insensivel a p_fb, a Conjectura sobrevive no regime que ela nomeia e a tese enfraquece: PARAR e reportar.

## Predicoes (escritas antes de ver E1-E3)
- E2, braco baseline: p99 cresce com p_fb (ramo de nuvem mais lento, 1841 contra 1532). Braco proposto: curva quase plana ou DECRESCENTE em p_fb (nuvem mais rapida no p99).
- E2: a aproximacao convexa (B.2) erra por varios por cento no braco baseline e acerta no proposto por coincidencia.
- E3 (lambda 2,6-2,8 comandos/s/AGV, borda proxima de 0,9-1,0): a fila aparece; mais contingencia ALIVIA a borda; p99 cai com p_fb, o oposto de "insensivel".
