# SAT-05 · Secondo estremo per alberi orientati

**Responsabile** 02 · **Versione** 1.0 · **Formulata nel ciclo** 27 novembre 2026 · **Stato scientifico** congettura verificata su un intervallo finito. L'originalità storica richiede un confronto bibliografico più ampio. `K` e il modello sono quelli di [SAT-04](../proofs/SAT_hybrid.md).

Per ogni `n≥4`, togliere dalla classe delle orientazioni di alberi su `n` vertici le stelle con tutti gli archi entranti. Si congettura che il massimo residuo valga `3·2^(n−2)−n+2`. Il lemma SAT-06 qui sotto calcola lo stesso valore per l'albero con archi `i→0` per `1≤i≤n−2` e `n−1→1`. È una stella entrante con un braccio suddiviso: il vertice nuovo punta lungo il braccio verso il centro. Un solo albero di dimensione ammessa con valore superiore confuta la prima affermazione. La prova di SAT-06 dà quindi il limite inferiore per ogni `n`. La forma dell'estremizzatore è stata ricavata dalle prime enumerazioni, quindi il riscontro sul campione generatore è esplorativo. La ricerca successiva per forme ha esteso l'intervallo.

| n | massimo SAT-04 | massimo dopo l'esclusione | forme di albero non etichettate | coppie forma–orientazione valutate |
|---:|---:|---:|---:|---:|
| 4 | 12 | 10 | 2 | 16 |
| 5 | 27 | 21 | 3 | 48 |
| 6 | 58 | 44 | 6 | 192 |
| 7 | 121 | 91 | 11 | 704 |
| 8 | 248 | 186 | 23 | 2 944 |
| 9 | 503 | 377 | 47 | 12 032 |
| 10 | 1 014 | 760 | 106 | 54 272 |

Il censimento per forme rappresenta tutte le orientazioni. Le permutazioni delle etichette che preservano la forma non cambiano `K`. Le coppie nella tabella contano anche orientazioni isomorfe della stessa forma. Il censimento indipendente con codici di Prüfer per `n≤7` ha gli stessi istogrammi completi, dopo ponderazione per il numero di etichettature della forma. Per la famiglia esplicita l'esperimento standard ha verificato direttamente la dimensione fino a `n=14`.

## SAT-06 · Calcolo esatto sulla famiglia esplicita

Scrivere `c=0` per il centro, `p=1` per il vertice intermedio e `l=n−1` per la punta del braccio. Le `k=n−3≥1` foglie rimanenti formano `H`. Per un prefisso sia `S` l'insieme delle foglie selezionate di `H`. Una firma simbolica è `(Q,e)`, dove `Q` sono i bit imposti a uno nel suffisso ed `e` è la parità di tutti i bit selezionati nel prefisso. Necessariamente `Q∩H=S`.

Per `S≠∅` il centro è imposto. I possibili `Q` sui tre vertici speciali sono esattamente `{c}`, `{c,p}`, `{c,p,l}`. Si realizzano scegliendo rispettivamente `(x_p,x_l)=(0,0),(1,0),(0,1)`. In ciascun caso il bit `x_c` commuta la parità senza modificare `Q`. Vi sono sei firme per ogni `S≠∅`.

Per `S=∅` si ottiene la tabella seguente. I bit seguono l'ordine `(x_c,x_p,x_l)`.

| Tripla | `Q` | `e` |
|---|---|---:|
| 000 | ∅ | 0 |
| 100 | {c} | 1 |
| 010 | {c,p} | 1 |
| 110 | {c,p} | 0 |
| 001 | {p,l} | 1 |
| 101 | {c,p,l} | 0 |
| 011 | {c,p,l} | 0 |
| 111 | {c,p,l} | 1 |

Le firme totali sono `6(2^k−1)+7=3·2^(n−2)+1`. Quando `Q` lascia almeno due bit liberi, l'intersezione dei supporti dei suffissi ammessi recupera `Q`, e ciascun suffisso rivela `e`. Tali firme sono quindi tutte distinte anche come residuali, con almeno due suffissi ciascuna. Per `Q=V` appaiono entrambe le parità: una dà il residuale vuoto, l'altra il singoletto del suffisso tutto uno. Per `Q=V\{i}` il vertice `i` può essere precisamente `l` oppure una delle `k` foglie di `H`. Il centro è sempre imposto quando tutte le foglie regolari sono presenti, mentre la presenza di `l` impone `p`. L'assenza di `l` è realizzata selezionando tutte le foglie regolari e `p`. Per l'assenza di una foglia regolare, selezionare tutte le altre e `l`. Se `k>1` vi è almeno una foglia regolare selezionata; se `k=1`, le ultime tre righe della tabella danno entrambe le parità per `{c,p,l}`. Ogni `i` ammesso dà entrambe le parità. Una produce come unico suffisso `V\{i}`, distinto per ogni `i`, l'altra duplica il singoletto tutto uno. Vi sono `k+1=n−2` tali duplicati oltre a una firma vuota. Il numero finale è `3·2^(n−2)+1−1−(n−2)=3·2^(n−2)−n+2`. ∎

## Tentativo di dimostrazione e ostacolo

Per un albero della classe rimanente vi sono almeno due bersagli. La prova di SAT-04 conta prefissi morti con uno zero e duplicati con due zeri. Essa dà `K≤2^n−2n+3`, insufficiente per la formula congetturata da `n=4` in poi: la distanza fra i due limiti è `2^(n−2)−n+1` per `n≥4`. Occorre contare anche identificazioni fra prefissi lontani dalla saturazione. Il semplice numero di bersagli o delle coppie attraversate da un arco non le controlla. Aggiungere un'implicazione può rendere distinti residuali di prefissi prima uguali; un argomento di monotonicità nel numero di archi ha un obbligo ulteriore.

L'obbligo matematico centrale è produrre il limite superiore per tutte le altre orientazioni di alberi. L'eventuale estensione agli altri grafi richiede un'analisi separata delle ipotesi. Un tentativo concreto è classificare i prefissi per lo stato di due archi orientati e costruire un'iniezione dai gruppi di duplicati in coppie di prefissi, con un conteggio uniforme dei casi di singoletto. L'obbligo importante è evitare di sottrarre due volte la stessa collisione. Il conteggio a `n=10` costituisce un test finito, privo di potere dimostrativo per un `n` arbitrario.

## SAT-07 · Una classe esclusa tramite un'involuzione

Nel modello SAT-04, supporre che `s→a` e che un vertice `a` punti a due pozzi distinti `b,d`. Un pozzo è un vertice privo di archi uscenti nella parte non diagonale. I quattro vertici sono distinti. Per `n≥4` vale

`K(D) ≤ 3·2^(n−2)−n+1`.

Infatti, sui `2^(n−1)` prefissi con `x_a=1`, commutare insieme `x_b` e `x_d` lascia invariata la parità. Le coordinate di uscita `y_b,y_d` sono già imposte a uno da `a`, e `b,d` non obbligano nessun'altra coordinata. L'operazione è un'involuzione senza punti fissi. Ogni coppia nella sua partizione ha quindi lo stesso residuale, e il ramo produce al più `2^(n−2)` residuali non vuoti.

Nel ramo con `x_a=0`, il prefisso che omette solo `a` è morto per l'arco `s→a` e la parità. Per ciascuno dei `n−2` vertici `j` diversi da `a,s`, il prefisso che omette `a,j` forza `a` e quindi ammette il solo suffisso `V`. Questi prefissi duplicano `n−3` volte la stessa riga viva. Il ramo ha quindi al più `2^(n−1)−1−(n−3)=2^(n−1)−n+2` residuali non vuoti. Il singoletto `{V}` è anche il residuale del prefisso pieno nel primo ramo. Nell'unione dei due insiemi di residuali il totale scende di almeno uno. La somma dei limiti dà l'enunciato. ∎

Il lemma vale anche per grafi con archi aggiuntivi che preservano le ipotesi. Esclude ogni albero con questo motivo locale dal ruolo di massimizzatore di SAT-05. Le orientazioni senza tale motivo rimangono nel dominio dell'obbligo universale.

## Due strategie falsificate

* **SAT-CE-05.** Un'ipotetica sottrazione separata di almeno `n−1` firme simboliche per ogni albero della classe fallisce sulla stella uscente. Con `x_c=0`, ogni sottoinsieme `S` delle foglie produce la firma `(S,|S| mod 2)`. Queste `2^(n−1)` firme danno residuali non vuoti distinti: con almeno due coordinate libere il loro minimo imposto si recupera per intersezione, mentre il solo caso con una coordinata libera ha il suffisso unico `V\\{c}`. Con `x_c=1`, `Q=V` e sono possibili entrambe le parità. Una firma dà `{V}`, nuova, l'altra è vuota. La perdita da `2^(n−1)+2` firme a `2^(n−1)+1` residuali vivi è esattamente uno. Per `n=4` il controllo diretto dà `10→9`.
* **SAT-CE-06.** Un albero orientato di cinque vertici con archi `0→2,0→3,1→0,4→1` ha 15 residuali non vuoti. Con l'arco aggiuntivo `2→4` il conteggio sale a 16. Il controllo confronta tutte le `32×32` valutazioni in ciascuna relazione. Sono state provate anche tutte le aggiunte singole per ogni grafo debolmente connesso su un massimo di quattro vertici, documentando la minimalità nella taglia. L'esempio impedisce di trasferire una disuguaglianza da un albero a ogni suo supergrafo assumendo monotonia di `K`.

Le istanze e i risultati sono in `counterexamples/SAT_stronger_guesses.json` ed `experiments/EA_refutations.json`.
