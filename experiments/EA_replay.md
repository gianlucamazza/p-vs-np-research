# EA · Riproduzione del percorso SAT

Eseguire dalla radice del repository. I programmi usano la libreria standard di Python. L'esecuzione registrata ha usato CPython 3.12.14 su Linux. Le istruzioni non richiedono chiavi, rete, compilatori o solver esterni.

```bash
python3 -B experiments/EA_reproduce.py --check experiments/EA_results.json
python3 -B experiments/EA_reproduce.py --tree7-only --check experiments/EA_tree7.json
python3 -B experiments/EA_reproduce.py --shapes-only --check experiments/EA_tree_shapes.json
python3 -B experiments/EA_refutations.py --check experiments/EA_refutations.json
python3 -B benchmarks/EA_profile.py --compare-structure benchmarks/EA_measurements.json
```

Il primo comando è il replay standard. I tre successivi completano il controllo scientifico esteso. Il quinto ripete il benchmark e confronta i soli campi deterministici. Ogni `--check` confronta l'intero JSON canonico byte per byte e termina con codice diverso da zero alla prima discrepanza. Per salvare tempi e memoria di una nuova macchina usare `--write` con un altro percorso a scelta. `EA_reproduce.py --deep` genera in stdout una vista cumulativa che unisce esperimento standard e censimento Prüfer a sette vertici.

| File | Ambito effettivamente calcolato | SHA-256 semantico |
|---|---|---|
| `EA_results.json` | 20 858 coppie CNF–ordine esaustive, cinque casi limite, 320 istanze 3-CNF con seed; 341 tagli di uguaglianza, 19 416 sistemi/rhs/tagli affini; grafi connessi su al massimo quattro vertici e alberi orientati etichettati fino a sei | `203c0c18aa328658f2bf3b07db251f3fdfdaa6e87966652a1fac8a283077bdf6` |
| `EA_tree7.json` | Tutti i 1 075 648 alberi orientati etichettati a sette vertici, istogramma completo dei numeri di residuali | `54fc167b98680cdfa60cd5fd68217c6559032ac6193597a9c4f02db9e78bfd98` |
| `EA_tree_shapes.json` | Tutte le forme di alberi non etichettati su 1–10 vertici e tutte le direzioni per forma, con molteplicità esatte di etichettatura | `cf112834a129953aa34d788b07b63633eeb28b3cf769adba0d412b034bb7c753` |
| `EA_refutations.json` | Confronto degli istogrammi dei due generatori per `n≤7`; test della formula congetturata su `4≤n≤10`; minimalità di SAT-CE-06, caso SAT-CE-05 e motivo SAT-07 | `2e9d0897c5c1d15da9cf2d33b042df5653e90808c85eb9ad4d7fe82390aaf7bb` |

### Copertura e indipendenza dei controlli

Per le CNF esaustive ogni clausola è un vettore di segni con valori negativo, assente e positivo; i duplicati non creano una nuova formula nel dominio esaustivo. Per `n≤2` si prendono tutti i sottoinsiemi di tutte le clausole, inclusa la clausola vuota. Con tre variabili il limite è di tre clausole. Ciascuna formula viene provata con ogni ordine e confrontata con una valutazione booleana brute-force. Gli esempi separati coprono duplicati, tautologie e variabili ignorate. Le 320 formule pseudo-casuali hanno 3–8 variabili e una permutazione campionata. Nel controllo affine si esauriscono tutte le matrici su `F₂` fino a tre righe e tre colonne, tutti i termini noti e tutti i tagli prefissi. Il calcolo di riferimento usa prodotti scalari sulle righe, quello candidato usa i ranghi delle colonne. Per le uguaglianze si prendono tutti i sottoinsiemi di variabili come possibile prefisso da zero a quattro coppie.

Il generatore etichettato ricostruisce ogni albero dal suo codice di Prüfer e orienta ciascun arco in entrambe le direzioni. L'altro generatore aggiunge una foglia a ogni possibile vertice di ogni forma più piccola. Ogni albero di taglia almeno due si ottiene in questo modo cancellandone una foglia. Per ogni radice si codifica ricorsivamente il multinsieme ordinato delle codifiche dei sottoalberi con delimitatori bilanciati. Per induzione due alberi radicati hanno la stessa codifica se e solo se sono isomorfi. Prendere il minimo su tutte le radici dà quindi un invariante completo dell'albero libero. La cardinalità dello stabilizzatore della radice è il prodotto degli automorfismi dei figli moltiplicato per i fattoriali delle molteplicità dei tipi di figlio. Moltiplicando per il numero di radici equivalenti si ottiene `|Aut(T)|` per orbita–stabilizzatore. Le `n!/|Aut(T)|` etichettature di una forma danno la molteplicità per ogni scelta delle direzioni del rappresentante. I due generatori concordano sui singoli coefficienti degli istogrammi, oltre alla cardinalità. Il censimento per forme a `n=10` ha calcolato 54 272 coppie forma–orientazione. Il numero ponderato di 51 200 000 000 è una copertura per isomorfismo.

I casi piccoli ibridi confrontano la rappresentazione per firma con le tavole complete della relazione, implementate separatamente. Il censimento degli alberi a taglia maggiore usa la caratterizzazione simbolica giustificata in `proofs/SAT_hybrid.md`. Il massimo combinatorio per la classe ristretta ha una prova su carta. La congettura SAT-05 sul secondo massimo dispone di un limite inferiore su ogni `n`, di un limite superiore su una sottoclasse e dell'esaustione fino a dieci vertici.

### Risorse osservate

Il benchmark costruisce 16 CNF/ordini, temporizza tre invocazioni senza tracing per ognuna, poi misura separatamente il massimo delle allocazioni Python con `tracemalloc`. Il JSON conserva singoli tempi, mediana, maschere massime, transizioni, variabili, clausole e dimensione binaria dell'input. Il tempo riguarda la chiamata completa all'algoritmo ricevente formula e ordine già materializzati; include la costruzione delle sue maschere. La misura di memoria esclude l'input già costruito e le allocazioni native esterne al tracing Python.

| Coppie | Ordine | Input in bit | Picco stati | Transizioni | Mediana locale | Picco allocazioni Python |
|---:|---|---:|---:|---:|---:|---:|
| 16 | tutte le `x` prima | 758 | 65 536 | 393 240 | 77,432 ms | 6 182 072 B |
| 16 | coppie adiacenti | 758 | 3 | 156 | 0,066 ms | 7 936 B |

Il tempo e le allocazioni dipendono dalla macchina. L'invarianza riguarda i conteggi, gli input generati e le conclusioni finite documentate.
