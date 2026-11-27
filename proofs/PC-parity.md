# Parità su archi e consistenza locale

Versione 1. Autori dei calcoli e delle dimostrazioni interne 03, 05, 08. Le proposizioni algebriche di base riproducono risultati classici sui grafi con segno. Le prove qui sotto sono matematiche in linguaggio naturale. I programmi Python verificano certificati e oggetti finiti. Lo stato formale di ogni enunciato è quello del registro centrale.

## PC-POT. Soluzione o ciclo dispari

Siano G=(V,E) un grafo semplice, finito, non orientato, b:E→F₂ e x:V→F₂. Ogni arco uv impone x(u)+x(v)=b(uv), con operazioni modulo due. Un ciclo è semplice e ha almeno tre archi. La somma delle etichette su ogni ciclo è nulla se e solo se esiste una soluzione. Se G ha c componenti connesse, comprese quelle isolate, in tal caso esistono esattamente 2^c soluzioni.

**Prova.** Sommando le equazioni di un ciclo ogni variabile compare due volte. Per la direzione inversa scegli una foresta ricoprente, fissa valore zero in una radice per componente e accumula lungo l'unico cammino dalla radice le etichette degli archi. I potenziali così ottenuti soddisfano gli archi della foresta. Per ogni altro arco uv, il suo ciclo fondamentale è composto da uv e dal cammino della foresta tra u e v. Somma zero su quel ciclo impone l'equazione di uv. Due soluzioni differiscono per una funzione costante in ciascuna componente, e ciascuna scelta di costanti dà una soluzione distinta. Il grafo vuoto ammette l'unica assegnazione vuota. La stessa costruzione restituisce il ciclo fondamentale esplicito quando il potenziale viola un'equazione.

Il procedimento e l'analisi del costo binario sono in [algorithms/PC-parity/README.md](../algorithms/PC-parity/README.md). Il caso dei grafi con segno compare in F. Harary e J. A. Kabell, *A simple algorithm to detect balance in signed graphs*, Mathematical Social Sciences 1, 131–136 (1980). [DOI](https://doi.org/10.1016/0165-4896(80)90010-4)

## PC-LOCAL. Un limite dell'ispezione di sottosistemi

Per k≥0 definisci L_k(F) come il predicato «per ogni sottoinsieme S delle equazioni di F con |S|≤k, esiste una soluzione di S». L'assegnazione può dipendere da S. Per ogni k esiste F insoddisfacibile con L_k(F) vero.

**Prova.** Scegli n=max(3,k+1) e un ciclo semplice con somma delle etichette uguale a uno. Per PC-POT il sistema completo è insoddisfacibile. Ogni sottoinsieme proprio degli archi è una foresta e ammette una soluzione per propagazione. Siccome n>k, tutti i sottosistemi ammessi sono propri. Questo confuta la regola che conclude SAT dal predicato L_k. Il calcolo di potenziali permette inferenze concatenate attraverso tutto il grafo.

**PC-MIN.** Nella famiglia dei soli cicli semplici, ordina una forma canonica per (n, peso di Hamming di b, b in ordine lessicografico), numerando gli archi (i,(i+1) mod n) per i=0,…,n−1. Il primo controesempio a L_k(F)⇒SAT è il ciclo qui sopra con b=(0,…,0,1). Infatti n≥3, e per n≤k l'intero sistema viene esaminato. A n ammissibile il peso dispari minimo è uno. La posizione finale dell'uno dà la prima tupla. La minimalità riguarda la famiglia e l'ordine dichiarati.

**PC-CNF.** Per ogni arco scrivi due clausole binarie, ciascuna delle quali vieta una delle due coppie di bit incompatibili. La 2-CNF di un ciclo con somma dispari ha 2n clausole. Togliendone una qualsiasi rimane esattamente un'assegnazione sui suoi n vertici. Infatti togliere l'intero arco dà un cammino con due soluzioni complementari. Entrambe violano l'equazione mancante e mostrano ai suoi estremi le due diverse coppie vietate. Delle due, esattamente una viola solo la clausola eliminata. Per monotonia, qualunque sottoformula propria della CNF ammette una soluzione. Il risultato concerne l'ampiezza dei nuclei insoddisfacibili rispetto all'inclusione, mentre l'algoritmo di PC-POT decide questa famiglia in tempo polinomiale.

## Riscontro su oggetti finiti

Tutti i 59 810 grafi semplici con ogni arco assente, etichettato 0 oppure etichettato 1 su n=0,…,5 vertici etichettati sono stati controllati contro le tavole di verità. Le 14 150 istanze soddisfacibili e le 45 660 insoddisfacibili hanno prodotto certificati validi. Nei cicli da 3 a 8 vertici sono state esaminate tutte le 504 etichettature, con 1 788 cancellazioni singole di equazioni e 3 576 cancellazioni singole di clausole su quelle insoddisfacibili. Per k=0,…,7 è stata controllata direttamente ogni sottocollezione di al più k equazioni dei testimoni minimi. Altri 120 grafi da 8, 10 e 12 vertici usano un seme fissato. Un grafo con n espresso su 258 bit e un solo arco verifica la gestione degli isolati compressi. Sei certificati alterati e cinque input malformati sono respinti.

I conteggi completi e il profilo di risorse sono archiviati in [PC-results.json](../benchmarks/PC-results.json), [PC-witnesses.json](../counterexamples/PC-witnesses.json) e [PC-resources.json](../benchmarks/PC-resources.json). Le formule per n arbitrario seguono dalle prove precedenti.
