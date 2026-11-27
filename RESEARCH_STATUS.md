# Stato della ricerca · ciclo 001

**P contro NP resta aperto.** Non è emerso un algoritmo deterministico polinomiale per tutte le istanze di SAT, né un lower bound che escluda tutti i decider polinomiali per un linguaggio in NP. Entrambe le polarità sono registrate come PROPOSED. Il gate di accettazione per il Millennio è chiuso. [Formulazione e stato del Clay Mathematics Institute](https://www.claymath.org/millennium/p-vs-np/)

**Livello 3 del programma.** Il ciclo ha derivato lemmi, fornito dimostrazioni e ottenuto il controllo del kernel e un audit indipendente per il risultato estremale SAT-04. «Nuovo» indica qui la derivazione nel programma. La ricerca di precedenti non certifica la priorità scientifica. I risultati riconosciuti nella letteratura sono attribuiti come tali. Non si rivendicano i livelli 4–7.

## Risultato principale

Una relazione su due blocchi di n bit impone che ogni bit acceso nel primo blocco accenda nel secondo il corrispondente bit e quelli indicati dagli archi di un digrafo D, e che i due blocchi abbiano la stessa parità. Dopo aver letto il primo blocco si contano i diversi insiemi **non vuoti** di completamenti possibili. Sui digrafi semplici debolmente connessi, per n≥3 il massimo è **2ⁿ−n**. Per n≥4 lo raggiunge soltanto una stella con tutti gli archi verso il centro, a meno di come si etichettano i vertici. L'ordine degli input è fissato. La relazione ammette sempre l'assegnamento tutto-zero e il teorema riguarda la rappresentazione di tutte le continuazioni.

Il teorema centrale e l'equivalenza per i massimizzatori sono formalizzati rispettivamente da PvsNP.Hybrid.exact_maximum e PvsNP.Hybrid.loopless_equality_iff. Il revisore ha controllato anche la corrispondenza fra l'insieme di residuali e selectedLive, ricostruito il conto e specializzato gli enunciati al tipo Fin n. [Nota con prova](reports/nota-di-ricerca.md) · [Verifica finale](reviews/07-final.md) · [Audit del kernel](formal/verification/results.json)

| Risultato | Dominio e grado di evidenza |
| --- | --- |
| Uguaglianza di due blocchi | A m=16 lo stesso input di 758 bit, inclusa la permutazione, dà 65.536 stati di picco con tutte le x prima delle y e 3 stati con ordine alternato. Sono 393.240 e 156 transizioni. Il limite centrale 2^m è dimostrato anche in Lean. |
| Secondo massimo SAT-05 | Esclusa la stella entrante, un albero con un braccio suddiviso realizza 3·2^(n−2)−n+2 per ogni n≥4. È il massimo osservato esaustivamente su tutte le orientazioni di alberi fino a n=10, dove vale 760. Manca il maggiorante generale. |
| Potenziali di parità | 59.810 grafi semplici con segno fino a 5 vertici: 14.150 SAT e 45.660 UNSAT confrontati con la semantica diretta. Si producono potenziali o cicli incoerenti verificabili. |
| Alberi e certificati | Due alberi fissi bastano su ogni 2-tree e un singolo albero può fallire. Per i 3-tree arbitrari la congettura sui due alberi ha certificati su 3.953 storie fino a 8 vertici. Un esempio da 44 vertici esclude le coppie che seguono l'ordine d'inserimento. |
| Risoluzione | 256 formule a due variabili, 95 SAT e 161 UNSAT; 161 confutazioni ricontrollate. Soundness del calcolo provata in Lean. Raffinamento del parser Python ancora aperto. |
| Circuiti minimi | Fra tutte le 16 funzioni di due ingressi, con soli NOR binari e x,y,0,1 gratuiti, solo XOR richiede 5 porte; XNOR ne richiede 4. I revisori hanno anche enumerato autonomamente le sequenze di porte. |

## Verifica e limiti

Il kernel di Lean 4.19.0, con Mathlib fissata per commit, ha verificato **43 teoremi nominativi**, ricontrollando 4.409 dichiarazioni transitive da un ambiente vuoto a trust 0. La ricostruzione da una seconda installazione ha dato lo stesso JSON di verifica. Gli unici assiomi standard riscontrati sono propext, Quot.sound e Classical.choice. I test negativi hanno respinto una falsa identità aritmetica, un termine di tipo errato, un assioma estraneo e un placeholder. Il gate per il Millennio respinge P⊆NP se presentato come prova di una qualunque delle due polarità.

Il registro comprende 37 claim, un grafo di 135 nodi e 219 archi, oltre alla bibliografia separata. I 43 teoremi Lean sono dichiarazioni del kernel; alcuni record matematici raggruppano più dichiarazioni. Nel modello concreto sono stati dimostrati P⊆NP, P⊆PSPACE, P⊆EXP e la composizione temporale a due stadi. Il profilo completo comprende 27 job e la suite di infrastruttura e risoluzione comprende 30 test. La compilazione della composizione in una singola DTM e Cook–Levin per le codifiche locali non sono formalizzati. L'attestazione tra le implementazioni LLM è una revisione sostanziale delle prove sottoposte al modello; la sua indipendenza e i limiti sono documentati. [Ruoli](agents/roles.md) · [Traccia del ciclo](reports/cycle-run.json)

**Obblighi prioritari.** Chiudere il maggiorante del secondo massimo SAT-05; decidere se il testimone PC-ORDER ammetta due alberi arbitrari con rango pieno; formalizzare il compilatore di composizione e allineare la codifica formale di SAT. Sono problemi concreti con criteri di falsificazione diversi. [Backlog per gli otto percorsi](ROADMAP.md)
