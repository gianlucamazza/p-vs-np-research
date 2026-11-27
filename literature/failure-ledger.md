# Registro di backtracking

| Tentativo | Falsificatore o premessa mancante | Condizione per riprenderlo |
| --- | --- | --- |
| Ogni ordine comprime le uguaglianze in pochi stati | Tutte le x prima di tutte le y danno 2^m stati. Gli stessi m vincoli hanno frontiera piccola in ordine alternato. | Esplicitare una classe di ordini e includere il costo per trovarne uno. |
| Ogni vincolo aggiunto riduce il numero di funzioni residue ibride | Una singola implicazione porta K da 15 a 16 su cinque vertici. | Individuare classi di archi per cui le partizioni dei prefissi si raffinano nella direzione desiderata. |
| I test di soddisfacibilità indipendenti su ≤k archi decidono CSP | Un ciclo inconsistente di lunghezza >k passa tutti i test. | Usare composizione dei vincoli e quantificare memoria e accesso. |
| Un albero scelto prima dei segni espone sempre il più corto ciclo dispari su un 2-tree | I 54 alberi ricoprenti del 3-sun lasciano fuori almeno un triangolo. | Due alberi fissi bastano per la classe; cambiare i quantificatori sui segni cambia il problema. |
| Due regole stazionarie o due alberi che seguono l'ordine bastano sui 3-tree | Regole: al più 18 profili su 24. Alberi con un unico genitore precedente: ricorrenza senza stati al livello quattro su un grafo da 44 vertici. | Ammettere alberi generali. Un risultato sugli stessi 49 stati non basta. |
| L'assenza di unità certifica SAT per una 2-CNF | Quattro clausole bloccano i quattro assegnamenti delle due variabili. | Passare alla chiusura per implicazioni o a certificati di risoluzione. |
| La gerarchia temporale produce un linguaggio NP difficile per tutti i polinomi | La costruzione classica produce un separatore in una classe temporale superiore. L'appartenenza a NP del separatore manca. | Identificare e dimostrare la classe del testimone con gli stessi quantificatori. |
| Una prova locale o il solo nome di un teorema chiude il Millennio | Il gate tipato respinge un autentico termine per P⊆NP presentato sia come uguaglianza sia come separazione. | Un termine chiuso per il preciso bersaglio e l'intera catena di audit. |

I precedenti storici documentati di Deolalikar e di Blum sono ricostruiti in letteratura con il punto contestato e la fonte. L'archivio distingue l'errore specifico da un'impossibilità di tutti gli approcci simili. [Bibliografia](../REFERENCES.md) · [Controesempi in JSON](../counterexamples/PC-witnesses.json)
