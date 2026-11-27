# Ricerca su P contro NP

**P contro NP resta aperto.** Il primo ciclo ha prodotto un teorema verificato in Lean sulla rappresentazione di funzioni booleane a un taglio fissato. Il repository conserva anche i controesempi, i risultati negativi e gli obblighi rimasti aperti. [English overview](README.md) · [Rapporto in PDF](reports/P_vs_NP_rapporto.pdf)

Su un digrafo debolmente connesso senza cappi, due blocchi di bit sono soggetti a implicazioni e a un vincolo di parità. Fissato il primo blocco, si contano gli insiemi non vuoti e distinti di completamenti del secondo. Il loro massimo è **2ⁿ − n** per n ≥ 3. Per n ≥ 4, lo raggiungono soltanto le stelle con tutti gli archi diretti verso il centro. La relazione ammette sempre l'assegnamento tutto zero. [Enunciato e dimostrazione](reports/nota-di-ricerca.md) · [Teoremi Lean](formal/lean/PvsNP/HybridStar.lean)

| Per consultare il progetto | Documento |
| --- | --- |
| Risultati acquisiti e congetture | [Stato della ricerca](RESEARCH_STATUS.md) e [prossimi obblighi](ROADMAP.md) |
| Modello matematico e letteratura | [Definizioni](definitions/problem.md), [riferimenti](REFERENCES.md) e [barriere](literature/barriers.md) |
| Esecuzione e revisione | [Ruoli](agents/roles.md), [protocollo](protocols/README.md) e [revisioni](reviews/README.md) |
| Riproduzione dell'intero ciclo | [Installazione e comandi](docs/reproduction.md) e [verbali originali](reports/README.md) |

Dalla radice del checkout, `python3 validators/integrity.py` confronta i file con il manifesto. Dopo il ripristino delle dipendenze, `python orchestrator/run.py --full` esegue tutti i 27 job. I risultati esatti sono registrati separatamente dai tempi e dai picchi di memoria osservati sulla macchina di esecuzione. [Guida ai contributi](CONTRIBUTING.md)
