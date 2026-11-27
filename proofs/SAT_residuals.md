# SAT-01–03 · Larghezza semantica a un taglio

**Responsabile** 02 · **Versione** 1.0. Gli invarianti sono riproduzioni o conseguenze elementari di risultati consolidati. Le prove seguenti esplicitano anche la funzione identicamente falsa, spesso omessa nelle rappresentazioni con soli stati raggiungibili e completabili.

Per una relazione booleana `F(u,v)`, il residuale `R_u` è l'insieme di suffissi `v` tali che `F(u,v)=1`. La larghezza semantica al taglio è la cardinalità dell'immagine di `u ↦ R_u`. Un programma che legge il prefisso una sola volta in un ordine fissato e decide correttamente per ogni suffisso deve distinguere ogni coppia di residuali differenti. Se due residuali differiscono, un suffisso nella loro differenza simmetrica richiederebbe due risposte diverse dallo stesso stato. Il principio si applica agli stati logici di un taglio; tradurre il conteggio in nodi interni di un OBDD ridotto con variabili saltate richiede specificare anche la convenzione sui terminali. [Bryant](https://doi.org/10.1109/TC.1986.1676819)

## SAT-01 · Coppie di uguaglianze

Per `m≥0`, la relazione è `E_m(x,y) = ∧_{i=1}^m (x_i ↔ y_i)`. La sua 2-CNF contiene `¬x_i∨y_i` e `x_i∨¬y_i` per ogni coppia. A un taglio arbitrario dell'ordine dato, sia `k` il numero di coppie con un estremo su ogni lato e `c` il numero di coppie completamente nel prefisso. Vi sono `2^k` residuali non vuoti e, in aggiunta, un residuale vuoto se e solo se `c>0`.

Un prefisso che viola una coppia completata produce il residuale vuoto e tale prefisso si può scegliere precisamente se `c>0`. Per un prefisso che rispetta tutte le coppie completate, ciascuna coppia aperta fissa il bit del proprio estremo futuro. Le coppie non iniziate restano uguaglianze intatte. Ogni scelta dei `k` bit è realizzabile, e le scelte diverse hanno completamenti non vuoti e disgiunti. Questo dimostra il conteggio, compresi il taglio vuoto, il taglio finale e `m=0`. Le maschere di SAT-ALG producono qui lo stesso conteggio, perché ogni coppia aperta lascia precisamente una tra due clausole non soddisfatte e ogni coppia intatta le lascia entrambe.

All'ordine `x_1,…,x_m,y_1,…,y_m` corrisponde larghezza centrale `2^m`. In ogni ordine per coppie adiacenti `k≤1`, dunque la larghezza totale non supera tre; il massimo è tre da `m=2` in poi. La famiglia è una dimostrazione asintotica di blow-up per compilazione in ordine fissato.

## SAT-02 · Sistema affine binario

Siano `A=[U|V]` e `b` su `F₂`. Il dominio di ciascun blocco contiene tutte le assegnazioni dei suoi bit, anche se una dimensione è zero. Se il sistema è incoerente ogni prefisso dà il residuale vuoto. Se il sistema è coerente, scrivere `S=im U`, `T=im V` e `d=rank U+rank V−rank A`. Vi sono esattamente `2^d` residuali non vuoti. Il residuale vuoto appare se e solo se `rank U>d`.

Il prefisso `u` richiede `Vv=b−Uu`. I termini noti raggiungibili costituiscono la classe affine `b−S`; quelli compatibili sono nell'intersezione con `T`. La coerenza fornisce un punto di questa intersezione, che è dunque un traslato di `S∩T`. Ogni termine compatibile dà una fibra non vuota, disgiunta da ogni fibra con termine noto distinto. La formula della dimensione di una somma dà `dim(S∩T)=d`, poiché `S+T=im A`. I termini noti raggiunti sono `2^(rank U)`, dei quali `2^d` compatibili. Con nessun termine incompatibile la funzione costante falsa è assente. Nel caso incoerente anche il prefisso di lunghezza zero produce l'unico residuale vuoto. Questo è il calcolo degli stati di un trellis per un codice lineare, espresso con sindromi e traslazioni affini. [Kashyap](https://doi.org/10.1137/070691152)

## SAT-03 · Clausole di implicazione fra due parti

Sia `G=(X,Y,E)` bipartito. Considerare `F(x,y)=∧_{(i,j)∈E}(¬x_i∨y_j)` al taglio `X|Y`. Per l'insieme `A` delle `x` vere, il residuale è l'insieme dei suffissi che contengono `N(A)=⋃_{i∈A}N(i)`. Tutti i residuali contengono l'assegnazione tutta uno. Il suffisso di supporto `N(A)` appartiene alla sua famiglia ed è l'unico minimo per inclusione. Perciò le famiglie diverse sono in biiezione con le unioni di vicinati distinte. Questa è l'operazione sottostante alla definizione di Boolean-width. [Bui-Xuan–Telle–Vatshelle](https://doi.org/10.1016/j.tcs.2011.05.022)

## Dipendenze e portata

Le prove usano verità booleane, indipendenza delle coppie, dimensione elementare di spazi vettoriali finiti e inclusione degli insiemi. Il conteggio dei residuali limita rappresentazioni con quell'ordine e accesso al prefisso riassunto in uno stato. Nessuna prova passa da questi risultati a un lower bound per tutte le macchine o tutti i circuiti. Relativizzazione e algebrizzazione bloccano inferenze generali che restano invariate nei modelli degli oracoli, non questi conteggi esatti su funzioni esplicite. Le prove non forniscono una proprietà grande, costruttiva e utile per tutte le famiglie di circuiti polinomiali richiesta nell'analisi di natural proofs.
