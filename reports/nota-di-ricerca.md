# Un estremo delle funzioni residue per implicazioni con parità

**Nota tecnica del ciclo 001, 27 novembre 2026.** Questo testo documenta un risultato del programma e le sue condizioni di validità. La verifica indipendente e il codice Lean sono allegati. La priorità della formulazione rispetto alla letteratura è aperta.

## Riassunto

Si considera una relazione booleana su due blocchi di n variabili, con implicazioni determinate da un digrafo e un vincolo globale di parità. Si dimostra che al taglio fra i blocchi il numero massimo di funzioni residue non vuote è 2ⁿ−n per n≥3, e si classificano tutti i massimizzatori per n≥4. Per il secondo massimo sulle orientazioni di alberi si ottiene un limite inferiore esatto su una famiglia e un limite superiore per una sottoclasse. Il censimento fino a dieci vertici indica una congettura precisa per il caso generale.

## Modello

Sia V un insieme finito di n vertici e D un digrafo semplice, senza cappi, connesso quando si ignorano i versi. Sia X il supporto dei bit assegnati nel prefisso, Y quello dei bit del suffisso. Si richiedono X⊆Y, che ogni arco da un vertice in X abbia il bersaglio in Y, e |X|≡|Y| mod 2. Indichiamo con R_D(X) l'insieme di tutti gli Y compatibili. K(D) conta quanti insiemi R_D(X) diversi e non vuoti si ottengono al variare di X. Le implicazioni antiparallele sono consentite. La relazione così definita ammette sempre X=Y=∅.

## Teorema e dimostrazione

**Teorema.** Per n≥3 si ha max_D K(D)=2ⁿ−n. Per n≥4 l'uguaglianza caratterizza la stella con un arco da ogni foglia verso il centro.

Si scrivano H=V∖X e J=V∖Y per gli indici mancanti. Un completamento richiede J⊆H, la stessa parità delle cardinalità dei due insiemi e, per ogni arco a→b con b∈J, anche a∈H.

*Se H={b} e b ha un arco entrante*, la condizione sull'arco forza J=∅, che ha parità sbagliata. Questa riga è morta. *Se |H|=2 e un arco vi entra dall'esterno*, al più un suo elemento può stare in J; la parità forza J=∅. Questa riga duplica quella di H=∅.

Se esistono due bersagli b e d distinti, si scelga un arco entrante in ciascuno. Per ciascun bersaglio ci sono almeno n−2 coppie che lo contengono ma lasciano fuori l'origine dell'arco scelto. Le due famiglie condividono al più la coppia {b,d}. Si perdono dunque almeno 2(n−2)−1 duplicati e due singoletti morti, per almeno 2n−3 prefissi eliminati. Per n≥3 sono almeno n e per n≥4 sono più di n. Con un unico bersaglio c la connettività obbliga ogni altro vertice a puntare a c. Nella stella il singoletto {c} è morto e tutte le n−1 coppie {c,j} duplicano la riga senza buchi, poiché n≥3.

Per vedere che la stella raggiunge il limite, si tengano tutti i prefissi tranne {c} e le coppie {c,j}, in coordinate H. Se c∉H, l'insieme ammissibile di buchi del suffisso ha massimo H. Se H=V, il suffisso J=V identifica questa riga da solo. Negli altri casi c∈H e T=H∖{c} ha almeno due elementi. Esiste una foglia fuori da H, quindi c∉J. Gli J ammessi sono precisamente i sottoinsiemi di T di parità opposta a |T|. La loro unione ricostruisce T poiché ogni elemento appartiene a qualche T privato di un elemento diverso, mentre T non è ammesso. Da qui si distingue questo caso dal caso con massimo H e si recupera univocamente il prefisso. Rimangono 2ⁿ−n righe distinte non vuote. Le due direzioni sono formalizzate in Lean per tutte le cardinalità indicate. [Formulazione e dati](../proofs/SAT_hybrid.md) · [Teoremi finali](../formal/lean/PvsNP/HybridStar.lean)

## Secondo massimo e falsificazione

Sostituendo un braccio con un cammino di due archi diretti verso il centro si dimostra K=3·2^(n−2)−n+2 per ogni n≥4. Esistono una prova costruttiva di questo valore e una verifica indipendente del conteggio. Per tutte le orientazioni di alberi che contengono il motivo s→a, a→b e a→d con due pozzi distinti, un'involuzione sui prefissi dà il maggiorante più forte 3·2^(n−2)−n+1. La maggiorazione per ogni altro albero resta da dimostrare. Il censimento completo fino a dieci vertici comprende 54.272 coppie forma-orientazione al solo n=10, con secondo massimo 760. Le molteplicità delle etichettature non sono conteggi di grafi effettivamente visitati dal programma. La supposizione che aggiungere un'implicazione possa solo ridurre K è falsificata da un esempio su cinque vertici con passaggio da 15 a 16. [Prove e congettura](../conjectures/SAT_second_extremum.md) · [Controesempi](../counterexamples/SAT_stronger_guesses.json)

## Rapporto con P contro NP

La quantità K misura quante funzioni diverse deve distinguere chi, letti i bit X, vuole ancora rappresentare esattamente tutte le continuazioni Y. Per la decisione esistenziale su questa famiglia si può già usare l'assegnamento tutto-zero. Un decider generale di SAT non è tenuto a rappresentare questi insiemi, a leggerli in quest'ordine o a materializzare ogni stato. La distanza fra le due specifiche è visibile nel teorema stesso. Per il contesto su OBDD, Boolean-width e trellis lineari si vedano Bryant, Bui-Xuan–Telle–Vatshelle e Kashyap nella bibliografia. [Riferimenti](../REFERENCES.md)
