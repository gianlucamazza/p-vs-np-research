# Ruoli ed esecuzione effettiva

| Ruolo | Sessione o assegnazione effettiva | Prodotto del primo ciclo |
| --- | --- | --- |
| 00 Orchestratore | Coordinatore principale | Modello scritto, tre riduzioni, risoluzione e matrici, tracciamento, replay e release Git. |
| 01 Letteratura | Processo dedicato con 04 | Bibliografia primaria verificata, precedenti vicini, tentativi falliti e censimento MCSP circoscritto. |
| 02 Ricerca di P=NP | Processo SAT con 06 | Solver esatto di frontiera, limiti in bit, relazione ibrida e seconda congettura. |
| 03 Ricerca di P≠NP | Processo di metodi e controesempi con 05/08 | Limite sugli oracoli locali, prova delle limitazioni dei modelli ristretti. |
| 04 Barriere | Stesso processo di 01 | Mappa con i quantificatori di BGS, RR, AW e ipotesi per i diversi approcci. |
| 05 Metodi | Processo di grafi con 03/08 | Potenziali, basi di cicli, portafogli di alberi e ostruzione su 44 vertici. |
| 06 Sperimentazione | Processo SAT e implementatori per singolo dominio | Profilazione, semantica diretta, enumerazione Prüfer e per forme. |
| 07 Revisione avversariale | Processo separato dagli autori | Prima ricostruzione cieca, falsificazioni, secondo passaggio, riproduzione indipendente. In seguito autore distinto di PC-PORTK, riletto da 05. |
| 08 Caccia ai controesempi | Processo di 03/05, con ulteriore ricerca indipendente in 02 e 07 | Minimizzazione, ricerca esaustiva, firmati, non monotonicità e alberi. |
| 09 Verifica formale | Processo Lean dedicato | Macchina concreta, riduzioni, inclusioni, replay del kernel e audit assiomi. |
| 10 Revisore indipendente | Processo separato da 07 e dagli autori iniziali | Censimento autonomo in C++, prova Lean distinta, poi autore della formalizzazione di conteggio. Le verifiche di quel modulo sono affidate a 07/09. |
| 11 Archivista | Coordinatore per il registro e un ulteriore processo dedicato per controlli avversariali | Indici, sigilli, DAG, gate per i due bersagli e test delle mutazioni. |

I dodici ruoli non pretendono dodici modelli distinti. Le sessioni usano la stessa famiglia di LLM e condividono il filesystem. L'indipendenza documentata riguarda il percorso di derivazione e il momento di accesso alle valutazioni. Il replay non richiede modelli linguistici, chiavi o chiamate esterne dopo il ripristino delle dipendenze. I runner avviano i processi dei checker; gli incarichi di ricerca LLM sono stati assegnati nell'ambiente della sessione. [Revisione iniziale 07](../reviews/07-blind.md) · [Revisione iniziale 10](../reviews/10-blind.md)
