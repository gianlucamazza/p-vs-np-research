# PC-PORTK. Alberi ricoprenti che espongono tutti i triangoli di un k-tree

**Autore** A07, versione 1, 2026-11-27. Questo enunciato è emerso durante il riesame avversariale. La prova generale è su carta. Il codice associato controlla istanze finite. L'attribuzione di priorità scientifica rimane aperta.

**Enunciato.** Fissato un intero $k\ge2$, sia $G$ un $k$-tree semplice finito. Esistono $k$ alberi ricoprenti $T_1,\ldots,T_k$ di $G$, scelti indipendentemente da un'eventuale segnatura degli archi, tali che ogni triangolo di $G$ è un ciclo fondamentale per almeno uno degli alberi. Se un vincolo di parità $z_u+z_v=b_{uv}$ su ciascun arco è globalmente inconsistente in $\mathbb F_2$, la famiglia espone almeno un ciclo inconsistente di lunghezza minima, pari a tre.

**Definizioni.** Una costruzione di $G$ inizia da $K_{k+1}$ e aggiunge successivamente un vertice collegato esattamente ai vertici di una $k$-clique preesistente. Chiamiamo questi vertici i genitori del nuovo vertice. Un triangolo è fondamentale per un albero ricoprente quando due dei suoi archi appartengono all'albero. Infatti l'aggiunta del terzo chiude proprio quel triangolo lungo l'unico cammino d'albero fra i suoi estremi. La segnatura è inconsistente su un ciclo quando la somma dei valori $b_e$ lungo il ciclo è uno.

**Costruzione.**

1. Colorare il grafo base con i colori $0,\ldots,k$, una volta ciascuno. Per $1\le c\le k$, inizializzare $T_c$ come la stella di $K_{k+1}$ centrata nel vertice di colore $c$.
2. All'aggiunta di $v$, i suoi $k$ genitori hanno colori distinti perché formano una clique già colorata propriamente. Colorare $v$ con il solo colore assente $a$. La colorazione resta propria.
3. In ciascun $T_c$ aggiungere un solo arco incidente a $v$. Se $a\ne c$, sceglierne il genitore di colore $c$. Se $a=c$, sceglierne il genitore di colore zero. Nel secondo caso $c>0$ garantisce l'esistenza di questo genitore.

Ogni albero iniziale ricopre la base. A ogni passo cresce mediante l'aggiunta di una foglia, quindi rimane un albero ricoprente del grafo corrente.

**Copertura dei triangoli.** Ordinare i tre vertici di un triangolo come $u,w,v$ dal più vecchio al più giovane. Per i vertici della base scegliere un qualunque ordine totale fisso. Vertici adiacenti hanno colori diversi. Se il colore di $u$ è $c>0$, entrambi gli archi $uw$ e $uv$ appartengono a $T_c$. Per un estremo successivo alla base questo segue dalla regola del genitore di colore $c$, perché ogni vicino più vecchio è un genitore; per due estremi nella base, segue dalla stella iniziale. Se $u$ ha colore zero, $w$ ha colore $c>0$. Quando $w$ è stato aggiunto ha scelto $u$ come genitore di colore zero in $T_c$, oppure $uw$ è già un arco della stella base. Quando $v$ è stato aggiunto ha scelto $w$ come genitore di colore $c$ in $T_c$, oppure $wv$ è un arco della stessa stella. In entrambi i casi due archi del triangolo appartengono al medesimo albero. Questo prova la copertura per ogni triangolo.

**Cicli inconsistenti.** In una componente connessa si fissano arbitrariamente una radice e il suo valore, e si propagano i valori lungo un albero ricoprente. Se un arco restante fallisce, il suo ciclo fondamentale ha somma dispari. Se ogni arco è compatibile, la segnatura ha una soluzione. Ogni ciclo semplice di lunghezza maggiore di tre in un $k$-tree possiede una corda. Se il ciclo è contenuto nella base, lo garantisce la completezza. Altrimenti i due vicini sul ciclo del suo vertice più giovane sono genitori e quindi adiacenti. La corda suddivide il ciclo in due cicli più corti. La somma delle loro parità è la parità del ciclo originale, perché il contributo della corda si cancella. Per discesa finita, ogni ciclo dispari nella segnatura contiene nella sua decomposizione un triangolo dispari. Il grafo è semplice, quindi nessun ciclo ha meno di tre archi. La copertura appena provata espone uno di questi testimoni minimi.

**Costo.** Con l'ordine di costruzione e le liste dei genitori forniti, inizializzare le $k$ stelle usa $O(k^2)$ scritture di archi. Per ogni nuovo vertice sono sufficienti una scansione dei $k$ colori parentali, un array indicizzato dal colore e $k$ scritture di archi. La costruzione richiede $O(kn)$ operazioni su parole di $O(\log(n+1))$ bit e l'uscita esplicita occupa $O(kn\log(n+1))$ bit. Una rappresentazione sequenziale può ottenere il lookup ordinando e scansionando le $k$ coppie colore/genitore a ogni passo. La verifica preventiva che una lista di genitori sia una clique e il recupero di un ordine partendo dalla sola lista di adiacenza sono operazioni distinte dal costo dichiarato.

**Portata.** Per $k=3$ si ottiene il limite superiore tre, indipendentemente dal numero di vertici. Il problema se bastino due alberi per ottenere rango pieno tramite i triangoli fondamentali è più debole della copertura di ciascun triangolo e rimane distinto. Una clique grande può ammettere un solo albero per la proprietà di rango. I $k$ alberi costruiti danno un limite superiore; la loro minimalità non è assunta. La costruzione utilizza realmente gli archi della clique dei genitori, quindi il passaggio a sottografi propri di $k$-tree richiederebbe un argomento ulteriore.

**Verifica deterministica.** Eseguire dalla radice del repository.

~~~sh
python3 reviews/07-k-tree.py --check
~~~

Il verificatore enumera grafi etichettati nell'ordine di costruzione, controlla connettività e numero di archi di ciascun albero e visita tutti i triangoli del grafo risultante. Per ogni triangolo esige un'intersezione di precisamente due archi con almeno un albero. Gli intervalli e i conteggi sono in `reviews/07-k-tree.json`. La dimostrazione generale non è stata formalizzata in Lean.

**Lavori collegati.** Per i cicli fondamentali, la teoria standard mostra che quelli di un singolo albero formano una base dello spazio dei cicli. Quando $G$ è un 2-tree, un albero espone tutti gli $n-2$ triangoli se e solo se è un tree 2-spanner. In un grafo non pesato quest'ultimo problema ammette un algoritmo di riconoscimento e costruzione lineare. La condizione di copertura appena provata riguarda invece i triangoli di una famiglia di alberi. [Diestel, *Graph Theory*, teorema 1.9.6](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/diestel1.pdf) · [Cai e Corneil, *Tree Spanners* (1995)](https://doi.org/10.1137/S0895480192237403).
