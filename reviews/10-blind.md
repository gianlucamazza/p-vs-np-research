# Ricostruzione indipendente del primo ciclo

**AUD-10-BLIND, agente 10, versione 1, 27 novembre 2026.** L'orchestratore ha fornito gli enunciati da verificare. Questa versione precede la lettura del codice degli autori, delle loro dimostrazioni e delle valutazioni degli altri revisori. I controlli finiti impiegano soltanto la libreria standard Python. La sigillatura è un digest di contenuti, non un servizio di marcatura temporale.

## Residui semantici di uguaglianze

Si fissi una bipartizione delle variabili in lette e da leggere. Due prefissi definiscono lo stesso residuo se danno lo stesso valore della formula per ogni suffisso. Per una congiunzione di uguaglianze fra coppie disgiunte, siano $s$ il numero di coppie divise e $h$ il numero di coppie lette interamente.

Una coppia letta e discordante produce la funzione costante falsa. Un tale prefisso esiste esattamente per $h>0$. Altrimenti il residuo è la congiunzione delle uguaglianze ancora intatte e delle $s$ condizioni unarie che copiano i bit delle coppie divise. Ogni vettore di $s$ bit è realizzabile: si scelgono entrambi i bit uguali in tutte le coppie completate. Due vettori diversi sono separati completando il suffisso secondo il primo e assegnando due zeri a ogni coppia ancora intatta. Risultano $2^s+\mathbf{1}_{h>0}$ residui totali. Il caso di zero coppie dà il solo residuo vero.

Nell'ordine bloccato con $m$ bit a sinistra e altrettanti a destra, al taglio centrale servono $2^m$ stati distinguibili. In un processo deterministico, se due vettori $a,b$ distinti producessero lo stesso stato, il completamento $b$ sarebbe accettato in entrambi i casi, pur essendo valido soltanto per $b$. Questo dimostra un limite al numero di stati. Uno stato può avere una descrizione di $m$ bit e un singolo input può percorrere una sola traiettoria. Il limite al numero di stati diventa un limite di tempo o di spazio esponenziale soltanto per una procedura che li materializza esplicitamente. Decidere la soddisfacibilità della famiglia è immediato con l'assegnazione interamente nulla. Per l'ordine intercalato il massimo è tre per $m\ge 2$.

## Taglio di un sistema affine

Per matrici su $\mathrm{GF}(2)$ si pongano $U=\operatorname{im} A_L$, $V=\operatorname{im} A_R$. Per ogni assegnazione sinistra con sindrome $t\in U$, le assegnazioni destre ammesse sono la fibra di $A_R$ sopra $b+t$. Fibre sopra elementi diversi di $V$ sono non vuote e disgiunte. I residui non nulli corrispondono quindi biunivocamente a $(b+U)\cap V$. Per un sistema consistente questa è una classe laterale dello spazio $U\cap V$, di cardinalità $2^d$, dove $d=\dim U+\dim V-\dim(U+V)$. Un residuo falso si realizza se e soltanto se $|U|>2^d$. Per un sistema inconsistente ogni residuo è falso. I casi senza variabili, senza righe o con matrici nulle seguono dalla stessa definizione.

Una prova che conta tutte le sindromi sinistre senza considerare quali il suffisso può realizzare fallisce già su $A_L=[1],A_R=[0],b=0$: i due residui sono vero e falso. Un numero esponenziale di fibre resta compatibile con la risoluzione polinomiale del sistema tramite eliminazione.

## Implicazioni bipartite

Le variabili prefisso sono tutte e sole le $x$, quelle suffisso tutte le $y$; gli archi $x\to y$ sono le sole clausole. Se il supporto dei bit $x$ veri è $T$, il residuo impone tutte le $y$ in $N$T$$. Si distinguono due insiemi forzati diversi ponendo a zero un elemento della differenza simmetrica e a uno tutto il resto. Ogni residuo è soddisfacibile, anche per $T=\varnothing$. La cardinalità è dunque il numero di unioni distinte dei vicinati. Con un prefisso arbitrario la descrizione mediante i soli $x$ assegnati può fallire: fissare per prima $y$ in $x\to y$ dà due residui, vero e $\neg x$.

## Vincoli di parità su grafi semplici

Ipotizzo un grafo finito non orientato semplice, bit $a_v$ sui vertici e un bit $b_{uv}$ per arco. Ogni equazione impone $a_u\oplus a_v=b_{uv}$. Sommando su un ciclo si annullano tutti i vertici, quindi la somma delle etichette deve essere zero. Viceversa, in ogni componente si scelga un vertice radice e gli si assegni zero. Si definisca $a_v$ come somma delle etichette sul cammino radice–vertice in un albero ricoprente. I vincoli sull'albero valgono per costruzione. Il ciclo fondamentale garantisce il vincolo su ciascun altro arco. Ogni componente, compresi i vertici isolati, ammette due scelte per il bit di radice e nessun'altra libertà. Il totale è $2^c$ per $c$ componenti, compreso il grafo vuoto. Un arco non rispettato e il cammino nell'albero sono un certificato controllabile di ciclo con somma uno.

Su un ciclo semplice con somma uno il sistema è inconsistente. Ogni sottoinsieme proprio di archi è una foresta e ammette una soluzione sulle stesse variabili. Per ogni intero $k\ge 0$ si ottiene un controesempio ai test di soddisfacibilità isolata di tutti i sottoinsiemi di al più $k$ archi con lunghezza $n=\max(3,k+1)$. Un grafo inconsistente deve contenere un ciclo di somma uno, di lunghezza almeno tre e maggiore di $k$ se supera i test; dunque servono almeno $n$ archi e almeno $n$ vertici. Sul ciclo con posizioni delle etichette fissate e ordinamento lessicografico $0<1$, il vettore di peso minimo e poi lessicograficamente minimo è $00\dots01$. Questo criterio non afferma che un assegnamento locale arbitrario si estenda sempre. La chiusura transitiva dei vincoli binari, ad esempio, può scoprire la contraddizione.

I vincoli appena studiati sono equazioni binarie con variabili sui vertici. Una formula di Tseitin con variabili sugli archi e cariche sui vertici richiede una traduzione separata.

## Trasferimento alla formulazione di Cook

Il tempo polinomiale uniforme richiede per ciascun linguaggio un decisore fisso e costanti fisse per tutte le stringhe. Per una riduzione many-one calcolata da un trasduttore deterministico che esegue al più $p$n$$ passi e scrive a velocità limitata, la lunghezza dell'uscita è al più $O(p$n$+n+1)$ anche se il modello permette di riutilizzare l'ingresso. Se il secondo decisore ha limite $q$m$$, il costo della composizione è al più una somma e una composizione di polinomi, includendo copia e simulazione. La preservazione del valore di risposta deriva dalla composizione di bicondizionali. Il trasferimento si applica a SAT attraverso la *specifica* ipotesi esterna di NP-completezza per riduzioni polinomiali dello stesso tipo. L'inclusione $P\subseteq NP$ usa un verificatore che ignora il certificato, con certificato vuoto disponibile. Un risultato di sola semantica sui predicati non verifica i costi di una macchina di Turing.

L'esistenza di un circuito per ciascuna lunghezza e di un algoritmo che trovi tali circuiti in tempo polinomiale sono due affermazioni diverse. Il teorema di gerarchia temporale che costruisce un linguaggio in EXP fuori da P non gli conferisce appartenenza a NP. Nemmeno il conteggio di stati in un singolo ordine conferisce un limite per tutti i decisori di SAT.

## Evidenza separata

L'enumeratore ricostruisce le tavole di verità esaminando assegnazioni complete. Il calcolo delle dimensioni delle immagini affini usa l'enumerazione delle immagini. Il controllo dei grafi firmati confronta tutti gli assegnamenti con tutti i cicli semplici del grafo completo e determina indipendentemente le componenti per chiusura transitiva. I numeri seguenti sono controlli finiti, con gli intervalli esatti nell'output JSON.

| Famiglia | Controlli eseguiti |
| --- | ---: |
| Uguaglianze disgiunte, da 0 a 5 coppie, tutti i sottoinsiemi prefisso | 1.365 tagli |
| Sistemi affini e tagli, 17 forme di matrice incluse dimensioni nulle | 38.768 consistenti e 15.093 inconsistenti |
| Grafi di implicazioni, da 0 a 3 vertici per parte | 689 grafi |
| Grafi semplici firmati, da 0 a 4 vertici | 421 consistenti e 340 inconsistenti |
| Cicli firmati di somma uno di lunghezza da 3 a 8 | 252 cicli e 1.788 cancellazioni di un arco |

Il file `10-independent.lean` contiene ricostruzioni separate della distinguibilità, della composizione semantica e dell'incoerenza del triangolo. Questa prima versione registra il sorgente; l'esecuzione del kernel e la revisione dei manufatti effettivi hanno un verbale separato. Nessuna parte di questa revisione dimostra P contro NP.

```sh
python3 reviews/10-enumerate.py | diff - reviews/10-enumeration.json
sha256sum -c reviews/10-blind.sha256
```
