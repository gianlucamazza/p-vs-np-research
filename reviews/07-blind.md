# Riesame avversariale indipendente, prima lettura

**Revisore** 07. **Versione** 1. **Data** 2026-11-27 UTC. Questa lettura parte dalle sole domande di ricerca assegnate. Al momento della scrittura il revisore non ha letto dimostrazioni, codice, risultati sperimentali o giudizi di altri agenti. I seguenti identificatori REV07 denotano osservazioni di audit e ricostruzioni, senza attribuzione di novità. La seconda lettura dei manufatti è un documento separato.

## REV07-01. Uguaglianze disgiunte e ordine di lettura

Sia $F_m=\bigwedge_{i=1}^m(x_i\leftrightarrow y_i)$, esprimibile con due clausole binarie per coppia. Fissati una permutazione delle $2m$ variabili, un taglio e un'assegnazione al prefisso, il residuo è la *funzione booleana su tutte le assegnazioni del suffisso*. Denoto con $c$ il numero di coppie completamente lette e con $q$ quello di coppie lette da un solo lato.

* Se il prefisso è incoerente su una coppia completa, il residuo è falso. Un tale prefisso esiste esattamente quando $c>0$.
* Per ogni prefisso coerente il residuo impone un bit specifico sui $q$ partner ancora da leggere e l'uguaglianza sulle coppie interamente future. Ogni vettore di $q$ bit è ottenibile e ammette un completamento. Due vettori diversi si distinguono completando il primo e scegliendo entrambe le variabili delle coppie future uguali a zero.

La larghezza semantica totale a quel taglio è dunque $2^q+\mathbf 1_{c>0}$. La larghezza dei soli residui soddisfacibili è $2^q$. Sono inclusi il prefisso vuoto, il suffisso vuoto e $m=0$. Al taglio centrale con tutti gli $x$ già letti si hanno $2^m$ residui. Con coppie consecutive ne restano al massimo tre se si conserva il falso (tre si raggiunge per $m\ge2$). La larghezza è essenzialmente sensibile all'ordine.

**Dimostrazioni errate da respingere.** «Ci sono $2^m$ residui, quindi servono $2^m$ bit per eseguire *un* confronto» è falsa. Un comparatore memorizza i primi $m$ bit e li confronta con il secondo blocco. Un argomento per conteggio impone almeno $m$ bit a un riassunto a lunghezza fissa in questo modello, inclusa tutta l'informazione persistente nella configurazione. «I residui sono $2^q$ in totale» è già falsa a suffisso vuoto per una sola coppia. «Ogni decisore SAT enumera questi residui» confonde la valutazione esatta quale funzione di assegnazioni future, o una particolare compilazione, con il singolo bit di soddisfacibilità della formula. Tutti gli $F_m$ sono soddisfacibili. In un diagramma decisionale ridotto con livelli saltati, il numero di funzioni residue al taglio non si identifica automaticamente con il numero di nodi etichettati dalla prossima variabile.

## REV07-02. Risposte dei suffissi per un sistema lineare binario

Sia $A_Pu+A_Sv=b$ su $\mathbb F_2$ e siano $U=\operatorname{im} A_P$, $V=\operatorname{im} A_S$. Le richieste sul suffisso sono i valori in $b+U$. Il residuo con richiesta $r$ è esattamente la fibra $\{v:A_Sv=r\}$. Per valori distinti, le fibre non vuote sono disgiunte e distinte. Tutti i valori $r\notin V$ producono la *stessa* fibra vuota.

Se $b\notin U+V$ tutte le fibre raggiunte sono vuote, dunque c'è un solo residuo totale e nessun residuo vivo. Altrimenti scelgo $r_0\in(b+U)\cap V$. La traslazione di questa intersezione per $r_0$ dà $U\cap V$. Scrivo

$$
d=\dim U+\dim V-\dim(U+V)=\operatorname{rank}(A_P)+\operatorname{rank}(A_S)-\operatorname{rank}(A).
$$

Vi sono $2^d$ fibre vive. Nel caso consistente una fibra vuota è raggiungibile se e solo se $\dim U>d$, perché $r_0+U\subseteq V$ equivale a $U\subseteq V$. Il numero totale è $2^d+\mathbf 1_{\dim U>d}$. Le dimensioni nulle sono ammesse. Una prova che ometta la consistenza fallisce su $0=1$. La prova che aggiunga sempre il falso fallisce sul sistema a zero equazioni. L'algoritmo di eliminazione può calcolare i ranghi senza materializzare le $2^d$ fibre. Questo limita le conclusioni di complessità che si possono ricavare contando le fibre.

## REV07-03. Vincoli firmati su un ciclo

Nel ciclo semplice $C_n$, $n\ge3$, siano $z_i\in\mathbb F_2$ e $z_i+z_{i+1}=b_i$ per indici modulo $n$. Sommando le equazioni i termini a sinistra si cancellano. La condizione necessaria è $\sum_i b_i=0$. È sufficiente fissare $z_0=0$ e propagare lungo il cammino che esclude l'ultima equazione. La condizione garantisce la chiusura. Con parità totale dispari, ogni sottoinsieme proprio delle equazioni è soddisfacibile perché il sottografo è una foresta. Su ciascuna componente si assegna una radice e si propaga. Come vincoli binari sulle variabili inizialmente libere, ciascun valore in ciascun dominio ha supporto su ogni arco. Perciò la sola consistenza d'arco avviata dai domini completi non rileva la contraddizione.

**Confini.** La parità totale dispari è possibile anche con $n$ pari. Se *tutti* gli archi rappresentano disuguaglianza, invece, serve $n$ dispari. La minimalità per cancellazione di un'intera equazione è diversa dalla minimalità per cancellazione di una clausola di una codifica CNF. Un test che restituisce soltanto «ogni sottoinsieme di al massimo $k<n$ equazioni è singolarmente soddisfacibile» dà la stessa risposta per firme globalmente coerenti e incoerenti. Non dimostra un limite per procedure che coordinano le assegnazioni locali, propagano relazioni fra coppie lungo un cammino, esaminano le etichette oppure aggregano la parità di tutti gli archi. Un ciclo può avere qualunque lunghezza e si risolve con una scansione; la consistenza di cammino può comporre $z_i+z_j=s$ e incontrare la discordanza. Un tentativo che sostituisca i sottoinsiemi di equazioni con la piena nozione di $k$-consistenza del CSP deve giustificare la diversa quantificazione.

## REV07-04. Riassunti deterministici, riduzioni e quantificatori

Se $h:\{0,1\}^m\to S$ è un riassunto deterministico del primo blocco e $g:S\times\{0,1\}^m\to\{0,1\}$ decide con esattezza $[a=b]$ per ogni $a,b$, allora $h$ è iniettiva. Se $h(a)=h(a')$ con $a\ne a'$, il suffisso comune $a$ dovrebbe produrre risposte sia vere sia false. L'enunciato ammette $m=0$, non richiede esistenza di una codifica efficiente di $S$ e non si applica da solo ad algoritmi probabilistici con errore. Un decoder che abbia accesso diretto al prefisso viola l'ipotesi di fattorizzazione. Un lemma astratto sull'iniettività deve essere collegato esplicitamente a una macchina che fattorizza la propria risposta attraverso $h$.

Per una riduzione many-one $L\le_p B$ occorre un'unica funzione totale computabile in tempo polinomiale con $x\in L\iff f(x)\in B$ per *ogni* stringa. Se il tempo è $p(|x|)$ e l'uscita viene scritta esplicitamente, la lunghezza dell'uscita è limitata da un polinomio. Con un decisore di $B$ di tempo polinomiale monotono $q$, un limite per la composizione è $p(n)+q(p(n)+O(1))$ a fattori di simulazione polinomiali fissati. Una sola implicazione sui sì ammetterebbe la falsa riduzione di ogni linguaggio al linguaggio universale mediante una costante. $\mathrm{SAT}\in\mathrm P\iff\mathrm P=\mathrm{NP}$ usa entrambe la completezza di SAT e $\mathrm P\subseteq\mathrm{NP}$. Un'interfaccia che riceva queste proprietà come ipotesi può verificarne l'uso logico; resta da stabilire l'istanza concreta se si dichiara verificata formalmente questa equivalenza per le macchine di Cook.

Un decisore polinomiale richiede $\exists M,c,k\;\forall x$ con correttezza e limite $c(|x|+1)^k$. Con $\forall x\;\exists M$ bastano due macchine costanti scelte conoscendo la risposta. Una famiglia di circuiti per lunghezza può incorporare un bit di consiglio non calcolabile. Ad esempio per qualsiasi insieme non decidibile di interi $H$, il linguaggio $\{1^n:n\in H\}$ ammette circuiti di dimensione lineare, che per ogni lunghezza scelgono un bit fisso e verificano che l'ingresso contenga solo uni. Il passaggio da una famiglia non uniforme a un algoritmo uniforme richiede quindi una dimostrazione.

## REV07-05. Inferenze sulla separazione da scartare

* Il teorema di gerarchia temporale dà, nelle sue ipotesi, linguaggi deterministici difficili. Per usarlo contro P per mezzo di quel linguaggio bisogna anche dimostrarne l'appartenenza a NP. L'inclusione $\mathrm{NP}\subseteq\mathrm{EXP}$ non fornisce tale appartenenza per il testimone scelto in EXP.
* L'esistenza di oracoli con risposte opposte a $\mathrm P^O=\mathrm{NP}^O$ esclude che un argomento valido uniformemente per ogni oracolo stabilisca la medesima risposta per tutti. Non attribuisce una delle due risposte al mondo senza oracolo né implica un verdetto d'indipendenza da un sistema assiomatico.
* Un limite per un ordine di lettura, per decodificatori di riassunti a una via o per una classe ristretta di circuiti non si estende ai circuiti generali o alle MT uniformi senza un ulteriore teorema. La famiglia di uguaglianze ha essa stessa circuiti di dimensione lineare.
* La copertura di tutte le istanze fino a una soglia finita è compatibile con un errore alla lunghezza successiva. Per qualsiasi $N$, il programma che esegue la ricerca esaustiva SAT fino a $N$ e risponde sempre sì oltre $N$ supera l'intero campione e sbaglia su formule insoddisfacibili arbitrariamente lunghe, per esempio mediante padding con clausole duplicate in una codifica che le ammetta.

**Esito della prima lettura.** Le ricostruzioni hanno modelli e controesempi determinati; nessuna fornisce un decisore polinomiale generale per SAT, né un limite per tutti i decisori polinomiali. I possibili punti di confusione da verificare nei manufatti sono l'inclusione del residuo falso, la consistenza globale prima del conteggio affine, la definizione del test locale, la complessità in bit e la fedeltà alle MT del formalismo per le riduzioni.
