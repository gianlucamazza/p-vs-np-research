# PC-PORT3. Due alberi per i cicli di un 3-tree

Versione 1. Traccia 03/05/08. Il ciclo ha prodotto evidenza sperimentale finita. La congettura è formulata qui come ipotesi di lavoro. La priorità storica dell'enunciato e dei lemmi accessori resta indeterminata.

Per ogni 3-tree finito G esistono due alberi ricoprenti T₁,T₂ tali che i triangoli che contengono due archi di T₁ oppure due archi di T₂ generino lo spazio binario dei cicli di G. Gli alberi possono dipendere da G e devono funzionare per ogni assegnazione di segni ai suoi archi. Possono essere scelti con piena conoscenza di G, senza rispettare l'ordine di costruzione.

Trattandosi di un enunciato universale sui grafi finiti, un solo G privo di tali alberi lo falsificherebbe. Un potenziale certificato negativo consiste nel rango massimo di tutte le coppie provate, con un'enumerazione completa e verificabile degli alberi o un argomento matematico che li copra tutti. Un testimone positivo su un singolo grafo consiste in due sottoinsiemi di archi ricoprenti, aciclici e con rango osservato m−n+1.

| Passo | Esito | Obbligo residuo |
| --- | --- | --- |
| PC-ONE, tutti i grafi con spazio dei cicli generato dai triangoli | Il 3-sun esclude un albero fisso, compresi gli alberi scelti esaminando tutto il grafo | Il solo limite inferiore in questa classe è almeno due |
| PC-PORT2 e PC-PORTK | Costruzioni dimostrate con due alberi per i 2-tree e k alberi per i k-tree | Per i 3-tree resta il divario fra due alberi ipotizzati e tre sufficienti |
| Tutte le storie dei 3-tree fino a otto vertici | 3 953 certificati controllati con eliminazione e con enumerazione delle etichettature normalizzate | La ricerca finita lascia aperto l'enunciato universale |
| PC-POLICY, coppie fisse di regole di colore | Tutte le 3 321 coppie falliscono su almeno un profilo terminale | Cambiare classe di regole o scelta globale |
| PC-ORDER, coppie di alberi che aggiungono una foglia alla volta | Un 3-tree ordinato di 44 vertici respinge ogni coppia di quella forma | Determinare il rango massimo di due alberi arbitrari su questo stesso grafo |

La prossima decisione matematica precisa riguarda il grafo di 44 vertici. Una ricerca di una coppia libera con certificato di rango β=83 potrebbe produrre un testimone positivo. Un limite superiore rigoroso di 82 per tale rango falsificherebbe la congettura. La ricorrenza sui 49 stati legge l'appartenenza dei tre archi di una faccia ai due alberi. Una futura ricorrenza per alberi arbitrari deve controllare anche come le componenti parziali si collegano attraverso i vertici del bordo e quali cicli possono diventare dipendenti dopo un'unione.

Queste proprietà misurano il contenuto dei certificati di contraddizione per grafi di parità. Il linguaggio di soddisfacibilità dei grafi con segni ha già un algoritmo polinomiale. Un risultato in un senso o nell'altro su PC-PORT3 avrebbe per oggetto la forma dei certificati. [Prove e modello](../proofs/PC-portfolio.md) · [Argomenti falsificati](../proofs/PC-order.md) · [Istanze riproducibili](../counterexamples/PC-witnesses.json)
