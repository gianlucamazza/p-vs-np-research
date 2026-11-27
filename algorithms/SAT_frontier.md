# SAT-ALG · Decisione uniforme per clausole residue

**Responsabili** 02, 06 · **Versione** 1.0 · **Implementazione** `algorithms/SAT_frontier.py` · **Controlli** `experiments/EA_reproduce.py`.

## Input e obiettivo

Una CNF con `n` variabili, `q` clausole e una permutazione esplicita `π` delle `n` variabili. Clausole vuote, ripetizioni, tautologie e variabili inutilizzate sono ammesse. Si decide se esiste una valutazione booleana che soddisfa la CNF. Un risultato intermedio registra tutti gli stati raggiungibili dopo ciascun prefisso. Uno stato morto rappresenta ogni prefisso che ha già reso falsa una clausola.

La codifica usata per contare i bit concatena Elias gamma di `n+1` e `q+1`, poi per ogni clausola Elias gamma della sua lunghezza aumentata di uno e i suoi letterali. Un letterale usa un bit di segno e `w=max(1,bit_length(n))` bit per l'identificatore positivo. La lista finale delle variabili in ordine usa `n w` bit. Il codice Python riceve la rappresentazione decodificata. Leggere e validare la codifica, rimappare le variabili e predisporre le maschere richiede tempo polinomiale nella lunghezza `B`. L’ordine esplicito garantisce `n ≤ B`, anche con numerosi identificatori inutilizzati.

## Transizione

Assegnare un bit a ciascuna clausola. Precalcolare `Good[i,b]`, maschera delle clausole contenenti un letterale che la scelta `π[i]=b` soddisfa, e `Last[i]`, maschera delle clausole la cui ultima variabile nell'ordine si trova in posizione `i`. Il bit di ogni clausola non ancora soddisfatta vale uno.

```
S ← {DEAD} se vi è una clausola vuota, altrimenti {maschera di q bit a uno}
per ogni posizione i nell'ordine:
    C ← lista vuota
    per ogni M in S e ogni b in {0,1}:
        se M = DEAD: aggiungi DEAD a C
        altrimenti:
            R ← M AND (NOT Good[i,b])
            aggiungi DEAD se R AND Last[i] ≠ 0, altrimenti R
    S ← ordinamento deterministico di C e rimozione dei duplicati adiacenti
restituisci (la maschera 0 appartiene a S)
```

La negazione della maschera è limitata logicamente ai `q` bit dal successivo AND con `M`, anche nell'implementazione con interi Python a precisione arbitraria. Il caso senza variabili restituisce il valore della CNF vuota o della congiunzione contenente una clausola vuota.

## Dimostrazione

Per induzione sul prefisso, uno stato raggiungibile è `DEAD` se almeno una clausola è già completamente assegnata e falsa. In ogni altro caso il bit `j` del suo stato vale uno esattamente quando la parte assegnata non ha soddisfatto la clausola `j`. Il caso iniziale segue dalle definizioni. La transizione elimina esattamente le clausole soddisfatte dal nuovo letterale. Una clausola falsa completa diventa tale nell'unica posizione della sua ultima variabile. Il test `R AND Last[i]` la rileva. Poiché ogni valore del nuovo bit è visitato, gli stati raccolti sono esattamente quelli raggiungibili. Alla fine una maschera in vita è zero e ha un prefisso completo soddisfacente. Viceversa, qualunque assegnazione soddisfacente produce la maschera zero. I due cicli sono finiti e l'ordine ha `n` posizioni.

Due prefissi in vita con maschera uguale hanno la stessa funzione residua sulle variabili successive. Possono esistere maschere diverse con la stessa funzione residua e prefissi in vita senza completamenti soddisfacenti. Ad esempio la CNF con clausole unitarie opposte ha ancora uno stato in vita prima di assegnare l'unica variabile. L'algoritmo calcola direttamente le maschere, senza un test di equivalenza semantica o un oracolo SAT.

## Risorse e famiglia avversaria

Sia `S≥1` la massima larghezza osservata, includendo lo stato morto. A un taglio, i bit delle clausole interamente lette sono zero in ogni stato in vita. I bit delle clausole interamente future sono uno. Se `w_i` clausole hanno almeno una variabile a ciascun lato, vi sono al più `2^w_i+1` stati e al più `2^i` stati raggiungibili. L'algoritmo effettua esattamente `2 Σ_{i=0}^{n−1} |S_i|` tentativi di transizione; registra anche quelli con origine viva separatamente. Per famiglie con un ordine dato e `max w_i=O(log B)`, la decisione e la costruzione esplicita degli strati hanno costo polinomiale.

Per specificare il modello di costo si può usare una RAM a bit con accessi e operazioni su parole di `d=O(q+log(B+2)+log(S+1))` bit fatturati `O(d)` per gli accessi, i confronti e le operazioni booleane qui usate. Per ogni strato bastano `O(S log(S+1))` confronti nell'ordinamento deterministico; tempo totale `poly(B)+O(n S log(S+1) d)` e memoria `O(poly(B)+S d)` bit per due strati, maschere statiche, indici e profilo numerico. La lista degli `n+1` contatori occupa `O(n log(S+1))=O(poly(B))`. Gli interi non hanno costo costante al crescere dell'input. Le mappe di preelaborazione in Python operano solo su indici dell'input. Nel modello multitape uniforme la macchina può ordinare sequenzialmente maschere a lunghezza fissa per merge sort in tempo polinomiale in `B`, `S` e nelle lunghezze contate. Anche appoggiandosi alla simulazione polinomiale standard tra i modelli, la promessa `w=O(log B)` conserva la classificazione in P. La costante temporale osservata in CPython non fa parte della prova.

Per le `m` uguaglianze tra coppie, l'ordine con tutte le `x` prima delle `y` ha `2^m` stati al centro, a fronte di `B=Θ(m log(m+1))`. Tale crescita supera ogni polinomio in `B`. L'ordine per coppie adiacenti ha larghezza al più tre. Il solver esplicito sviluppa tutti gli strati anche quando la CNF è facilmente soddisfacibile. La famiglia esclude una garanzia polinomiale uniforme per **questa** procedura che riceve un ordine arbitrario. Per decidere le sole uguaglianze basta per esempio l'assegnazione tutta zero. Un riconoscitore generale di istanze con un buon ordine, oppure una diversa decisione SAT polinomiale per ogni CNF, richiedono prove ulteriori. [Bova–Slivovsky](https://doi.org/10.1007/s00224-016-9715-z) · [Bryant](https://doi.org/10.1109/TC.1986.1676819)

## Altri candidati e riduzioni

La classificazione affine in `algorithms/SAT_frontier.py` usa eliminazione gaussiana binaria e trova in tempo polinomiale nello spazio della matrice densa il numero di residuali a un singolo taglio. In dettaglio, con `h` righe e `n` colonne ogni inserimento di colonna incontra al più `h` pivot e ogni XOR costa `O(h)` operazioni di bit. Per un numero costante di ranghi il lavoro è `O((n+1)(h+1)^2)` operazioni booleane più indicizzazione polinomiale; la base usa `O(h^2)` bit, oltre alla matrice e all'output binario di lunghezza `O(h+1)`. L'invariante mantiene una base triangolare dello spazio generato. Ogni eliminazione abbassa il pivot e termina. Il predicato «`b` è nell'immagine» decide la soddisfacibilità affine. La prova SAT-02 spiega la formula e i casi disgiunti. Il linguaggio affine riceve esplicitamente la matrice e il vettore. Una trasformazione di qualsiasi 3-CNF in un sistema affine equisoddisfacibile, polinomiale e uniforme, rimane un obbligo interamente aperto.

La procedura ibrida SAT-04 enumera i prefissi di un taglio rappresentando esattamente ogni residuale tramite insieme imposto e parità. L'istanza richiede `n` bit per parte, archi elencati in binario e un vincolo XOR esplicito. Inserire la parità in una CNF con variabili ausiliarie può cambiare il taglio e il suo conteggio. L’analisi riguarda la relazione booleana sugli `x,y` originari. I problemi decisionali generali di colorazione a tre colori, cricca di dimensione `k` e ciclo hamiltoniano si riducono in tempo polinomiale a SAT tramite verificatori e Cook–Levin; la dimensione e il numero di stati del solver dipendono dalla formula prodotta. Nessuna promessa sulla sua larghezza segue dalla riduzione.
