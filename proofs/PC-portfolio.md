# Quali triangoli certificano una contraddizione di parità?

Versione 1. Traccia 03/05/08. Un *k-tree* parte dal grafo completo su k+1 vertici. Ciascun nuovo vertice viene connesso precisamente a una clique preesistente di k vertici. Il grafo finale è semplice e connesso. Per «ordine di costruzione» si intende l'ordine di queste aggiunte. Tutto il calcolo di rango usa il campo F₂.

## Criterio e conteggio dei falsi positivi

Scrivi Z per lo spazio dei cicli di G, cioè i vettori di spigoli con grado pari in ogni vertice. Per un grafo con n vertici, m archi e c componenti, la sua dimensione β è m−n+c. Una foresta ricoprente ha n−c archi e ciascuno dei restanti identifica un ciclo fondamentale. Questi β cicli sono indipendenti perché il proprio arco fuori foresta compare solo in uno di essi. Generano Z sottraendo da un elemento di Z i cicli dei suoi archi fuori foresta. Resterebbe un sottografo a gradi pari di una foresta, necessariamente vuoto.

Un triangolo è fondamentale rispetto a un albero T se esattamente due dei suoi archi appartengono a T. Per una famiglia di alberi si prendono tutti i triangoli fondamentali in almeno uno di essi, indi il loro span S⊆Z di rango s. Il test di parità di questi triangoli respinge ogni etichettatura incoerente esattamente quando s=β. Infatti le etichette accettate formano S⊥, mentre le coerenti formano Z⊥ per PC-POT. Siccome Z⊥⊆S⊥, i falsi positivi sono esattamente 2^(m−s)−2^(n−c). Sull'uniforme in F₂^m la relativa probabilità si ottiene dividendo per 2^m.

La lettura topologica ha un significato preciso. Sia K il complesso di dimensione al più 2 con tutti i vertici, tutti gli archi e le facce triangolari osservate. Le 1-cocatene a cobordo nullo sono esattamente S⊥ e i cobordi dei potenziali sono Z⊥. Di conseguenza H¹(K;F₂) ha dimensione β−s. Questa identità deriva dalle matrici di incidenza e dal calcolo precedente. Nessuna ipotesi su P versus NP vi compare.

## PC-ONE. Un solo albero può perdere un triangolo dispari

La proposizione falsificata sostiene che, in ogni grafo con spazio dei cicli generato dai triangoli, un albero fissato possa sempre mostrare un triangolo fondamentale dispari per ogni etichettatura incoerente.

Prendi il *3-sun*. Ai tre vertici di un triangolo a,b,c aggiungi x_ab, x_bc, x_ca, ciascuno adiacente solo agli estremi del corrispondente arco del triangolo. I quattro triangoli (centrale e tre esterni) formano una base perché ciascun triangolo esterno ha uno spigolo privato e β=9−6+1=4. Un albero ha esattamente β cicli fondamentali, quindi raggiungere rango β con quelli triangolari richiederebbe che tutti fossero triangoli. In tal caso ciascun arco di G dovrebbe avere distanza al più due in T. Se ab è assente in T, il vertice x_ab vi ha almeno un arco incidente. Se ne avesse uno solo, verso a, allora dist_T(x_ab,b)=1+dist_T(a,b)≥3. Vale lo stesso scambiando a e b. Dunque entrambi i suoi archi dovrebbero appartenere a T. Per ognuna delle tre coppie centrali si ottiene in T un cammino lungo uno o due attraverso il rispettivo vertice privato. I tre cammini formano un ciclo. Ne segue che ogni albero ha un arco e fuori albero con ciclo fondamentale di lunghezza almeno quattro.

Etichetta solo e con uno. L'unico ciclo fondamentale dispari di T è quello di e. Siccome ogni arco di questo grafo appartiene a un triangolo, esiste un triangolo dispari. Ciò confuta la proposizione anche per alberi scelti dopo avere esaminato il grafo ma prima delle etichette. Un albero scelto conoscendo la specifica etichettatura è un diverso ordine di quantificatori.

Tra i 54 alberi ricoprenti del testimone, 30 hanno rango osservato 2 e 24 rango 3. La ricerca su tutti i grafi etichettati sino a cinque vertici ha trovato rispettivamente 1, 19 e 431 grafi connessi con rango ciclico positivo e generato dai triangoli su 3, 4, 5 vertici. Ciascuno ammette un albero sufficiente. In tale classe sei è quindi il minimo numero di vertici di un controesempio. Il problema degli alberi di dilatazione due è classico. [L. Cai e D. G. Corneil, *Tree Spanners*, SIAM Journal on Discrete Mathematics 8 (1995)](https://doi.org/10.1137/S0895480192237403).

## PC-PORT2. Due alberi bastano sui 2-tree

Sul triangolo iniziale 012 scegli T₁ con archi 01,02 e T₂ con archi 01,12. All'aggiunta di v sopra l'arco ab, con a<b, aggiungi av a T₁ e bv a T₂. Ogni albero rimane ricoprente e l'unione dei loro archi continua a coprire G. Il triangolo vab è fondamentale nell'albero che contiene ab, poiché quello stesso albero comprende uno tra av e bv. Il triangolo iniziale è fondamentale in entrambi.

Ogni passo produce un solo nuovo triangolo e aumenta β di uno. Tale triangolo è indipendente dai precedenti, come si vede sul nuovo arco av. Per induzione i triangoli così coperti formano una base. Il 3-sun è un 2-tree e mostra che in generale il numero due è raggiunto.

## PC-PORTK. Audit della costruzione a colori di 07

Il revisore 07 ha trovato che k alberi espongono tutti i triangoli di ogni k-tree (k≥1). La prova seguente ricontrolla il passo critico senza assumere l'esito del calcolo. Colora la clique iniziale con 0,…,k e ogni nuovo vertice con il colore assente nei k genitori. Per c=1,…,k crea un albero iniziale a stella centrato nel vertice di colore c. Inserendo v di colore a, collega v nell'albero T_c al genitore di colore c quando a≠c, al genitore di colore 0 quando a=c. Tale genitore esiste ed è unico. A ogni passo si aggiunge una sola foglia.

Ordina i vertici di un triangolo come u<w<v, spezzando a piacere le parità d'età nella clique iniziale. Se u ha colore c>0, uw e uv appartengono a T_c per la regola del genitore di colore c, oppure per la stella iniziale. Se u ha colore zero, sia c il colore di w. L'arco uw appartiene a T_c per la scelta del genitore zero da parte di w. L'arco wv appartiene allo stesso albero perché w ha colore c. Ciascuna conclusione vale anche per archi iniziali. I due archi comuni fanno del triangolo un ciclo fondamentale.

I triangoli generano lo spazio dei cicli di un k-tree. Già nella base completa lo fanno i triangoli di una stella. Inserendo un vertice su k genitori, il rango cresce di k−1. Fissando un genitore e collegandolo agli altri k−1 tramite i triangoli nuovi si ottengono k−1 vettori indipendenti modulo il vecchio spazio, come si vede sugli archi incidenti al nuovo vertice. La costruzione fornisce il limite superiore di tre alberi per i 3-tree. L'enunciato PC-PORT3 con due alberi arbitrari resta da decidere. [Ricostruzione e test del revisore](07-portfolio.md)

## Ricerca riproducibile della coppia di alberi

L'esperimento ha costruito e controllato 11 464 coppie per storie di 2-tree da 3 a 8 vertici. Per ogni storia di 3-tree da 4 a 8 vertici, 3 953 in totale, ha trovato un certificato con uno o due alberi. Il conteggio distingue le storie etichettate nell'ordine d'arrivo. Due storie isomorfe possono essere incluse entrambe. Il numero di alberi restituito da una ricerca terminata sul primo certificato è un limite superiore per l'istanza. Un controllo ricalcola il rango, un secondo enumera tutte le etichettature normalizzate sugli archi fuori dal primo albero e ricostruisce i triangoli dai suoi cammini di due archi e da quelli dell'altro. La normalizzazione sottrae il potenziale che annulla le etichette del primo albero e preserva tutte le parità di ciclo. [Conteggi e digest dei certificati](../benchmarks/PC-results.json)
