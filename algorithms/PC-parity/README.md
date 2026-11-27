# Algoritmi per equazioni binarie di parità

Il decisore `solve(n, edges)` in [parity.py](parity.py) accetta un intero n≥0 e una lista di m triple (u,v,b) con 0≤u,v<n, u≠v e b binario. Le coppie non orientate sono distinte. I casi con molti vertici isolati sono ammessi. La codifica di riferimento è gamma di Elias di n+1, gamma di m+1, poi per ogni arco due estremi di w=max(1,⌈log₂ n⌉) bit e un bit per il segno. Si usa w=1 per n=0. Il programma riceve la versione decodificata. La lunghezza esatta L della codifica è calcolata con `encoded_bits`.

## Potenziali e certificato

~~~text
ordinare e indicizzare gli estremi distinti, conservando l'ID originale degli archi
costruire le liste di adiacenza sugli s estremi attivi
per ogni radice attiva non visitata, inizializzare valore zero ed esplorare in ampiezza
    attraversando l'arco uv di segno b, il valore atteso in v è valore[u] XOR b
    su prima visita, fissare il valore e memorizzare arco al padre e profondità
    su disaccordo, estrarre il cammino in foresta fra u e v e chiuderlo con uv
    restituire subito il ciclo se è stato estratto
restituire il potenziale con zero di default e c = n − s + numero di radici attive
~~~

Ogni vertice entra al massimo una volta nella coda, ciascuna lista di adiacenza viene percorsa al massimo una volta, e nella ricostruzione del ciclo la profondità diminuisce ad ogni salita. Un ciclo restituito è semplice perché i cammini al padre convergono nel primo antenato comune. Per costruzione ha somma uno. Se la visita termina con successo ogni equazione è stata controllata. Le componenti isolate danno esattamente n−s gradi di libertà aggiuntivi. [Prova e formula esatta per il numero di soluzioni](../../proofs/PC-parity.md)

Nel modello RAM con parole di O(W) bit, W=max(1, bitlength(n+1), bitlength(m+1)), ordinare e comprimere gli estremi e cercarli per bisezione costa O((m+1) log(m+2)) confronti e operazioni di parola. Dopo questo preprocessing il nucleo esamina al massimo 2m voci d'adiacenza e usa O(s+m+1) operazioni di parola, con s≤2m. La parte deterministica del decisore usa ordinamento e vettori. Con accesso indicizzato a costo logaritmico e confronto, incremento o copia di W bit a costo O(W), il tempo totale è O((m+1) log(m+2) W) e lo spazio O((m+1)W) bit, comprendendo il certificato. Sulla macchina di Turing si può implementare ciascun accesso indicizzato con una scansione sequenziale di tutte le celle di lavoro e un contatore di O(W) bit. Anche addebitando O((m+1)W²) passi per accesso, il tempo resta O((m+1)² log(m+2)W²), polinomiale in L. Non vi sono assegnazioni intere di n bit da produrre su input compatti. Il certificato SAT rappresenta gli isolati col valore zero di default e restituisce l'esponente c del numero di soluzioni, che si codifica in O(log(n+2)) bit.

Il verificatore `validate` valuta l'assegnazione e riconta le componenti con insiemi disgiunti, oppure controlla una passeggiata chiusa semplice, i suoi ID e la somma dispari. Nei test su n≤12 un ulteriore oracolo costruisce direttamente la tavola di verità da ogni equazione. L'esplosione dell'oracolo è contabilizzata nel budget sperimentale. L'equivalenza con la 2-CNF dei vincoli XOR è dimostrata separatamente. Istanze di SAT con clausole generiche restano fuori dal dominio del decisore.

## Ricerca esatta di due alberi su un grafo fissato

[portfolio.py](portfolio.py) riceve un grafo semplice connesso con n≥1, archi ordinati lessicograficamente, e cerca due alberi osservando i triangoli fondamentali. Usa maschere di archi e rango binario esatto.

~~~text
enumerare i triangoli e rifiutare subito se il loro rango è inferiore a β=m−n+1
per ogni sottoinsieme di n−1 archi in ordine lessicografico
    verificarne l'aciclicità e continuare solo se è un albero ricoprente T
    calcolare l'insieme U dei triangoli con due archi in T
    se il suo rango è β, restituire T
    confrontare U con le coperture già visitate, restituendo la prima coppia a rango β
    conservare le sole coperture massimali per inclusione
se l'enumerazione termina, riferire che la coppia non esiste
~~~

Due archi di un triangolo in un albero ne fanno esattamente il cammino tra gli estremi del terzo. I triangoli fondamentali di un singolo albero sono indipendenti. Per gruppi di due alberi la funzione usa eliminazione gaussiana binaria. Sostituire una copertura con un suo sovrainsieme può solo aumentare il rango della sua unione con una terza. La dominanza non elimina perciò l'ultima possibilità di trovare un testimone, e ogni risposta positiva è ricontrollata. I limiti dei cicli sono finiti.

Siano H=binom(m,n−1) e t≤binom(n,3) il numero di triangoli. Per una singola eliminazione su t vettori di m bit bastano O(t·m²) operazioni elementari sui bit. Un limite conservativo complessivo, che include scelta dei sottoinsiemi, test di aciclicità, confronti tra coperture e rango delle coppie, è O((H+1)² (n+m+t+1)^5) operazioni su bit nel modello ad accesso indicizzato logaritmico. Lo spazio è O((H+1)(m+t+1)+(n+m+t+1)^3) bit con rappresentazioni esplicite, a meno del costo logaritmico degli indirizzi. Una scansione sequenziale di questi oggetti dà una simulazione su nastro con ulteriore overhead polinomiale nella memoria utilizzata. H può essere esponenziale. L'uso concreto è una ricerca finita di testimoni. Nel caso dei 2-tree la costruzione diretta legge una storia data e per ogni inserimento aggiunge due archi, uno per albero. I costi di ordinamento e rimappatura delle etichette sono polinomiali.

## Riproduzione

I comandi si eseguono dalla radice del repository con CPython 3.12 e la sua libreria standard.

~~~sh
python3 experiments/PC-reproduce.py --check
python3 experiments/PC-reproduce.py --profile
~~~

Il primo comando ricrea entrambi i file canonici di evidenza, li confronta in memoria e restituisce errore alla prima divergenza. `--write` salva esplicitamente i due file deterministici. `--profile` stampa nuovi tempi e picchi di allocazione senza riscrivere il riferimento. Il profilo usa sette misure temporali dopo un riscaldamento e misura a parte il picco di allocazioni Python. I contatori del nucleo, i bit dell'input, il tempo monotono e lo spazio allocato sono riportati separatamente. Il tempo e lo spazio di preparazione esterna dell'input non fanno parte del profilo. I valori deterministici e le osservazioni di macchina sono in [PC-results.json](../../benchmarks/PC-results.json), [PC-witnesses.json](../../counterexamples/PC-witnesses.json) e [PC-resources.json](../../benchmarks/PC-resources.json).
