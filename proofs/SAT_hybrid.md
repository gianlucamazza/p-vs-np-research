# SAT-04 · Estremo per parità e implicazioni su due parti

**Responsabile** 02 · **Versione** 1.0 · **Data** 27 novembre 2026. Risultato derivato nel ciclo. La priorità scientifica della formulazione non è stabilita. L'enunciato su ogni `n` ha una prova combinatoria qui sotto. Le verifiche finite e le eventuali formalizzazioni di casi speciali sono evidenze distinte.

## Relazione e predicato contato

Sia `V={0,…,n−1}` e `D` un grafo orientato semplice, senza cappi, debolmente connesso su `V`. Sono ammesse entrambe le direzioni di una coppia di vertici. A ogni vertice corrispondono due bit `x_i,y_i`. Una coppia di assegnazioni `(x,y)` è valida quando valgono tutte le condizioni seguenti.

1. Per ogni `i`, `x_i=1` implica `y_i=1`.
2. Per ogni arco `u→v` in `D`, `x_u=1` implica `y_v=1`.
3. Le cardinalità dei supporti di `x` e `y` hanno la stessa parità.

L'input è la relazione con un vincolo di parità esplicito. Fissato il taglio dopo tutte le `x` e prima delle `y`, a ogni `A=supp(x)` associate `R_D(A)={Y⊆V : (A,Y) è valido}`. Scrivere `K(D)=|{R_D(A) : A⊆V e R_D(A)≠∅}|`. Due prefissi con lo stesso residuale non vuoto contribuiscono uno. I prefissi senza completamenti contribuiscono zero.

## Teorema e prova

Per ogni `n≥3`, il massimo di `K(D)` sui grafi descritti vale `2^n−n`. La stella i cui archi puntano tutti verso il centro raggiunge il massimo. Per `n≥4` è l'unico massimizzatore a meno di isomorfismo. La conclusione vale anche restringendo la classe alle orientazioni di alberi, che contengono la stella.

**Limite superiore.** Indichiamo un prefisso col suo insieme di zeri `Z=V\A`.

* Se un vertice `v` è bersaglio di un arco, il prefisso `Z={v}` non ha completamenti. Infatti tutti i bit `y` degli altri vertici sono imposti a uno dalle diagonali e un arco entrante impone anche `y_v=1`. Le parità differiscono.
* Se `Z` ha taglia due e un arco entra in `Z` da `V\Z`, al più un bit di `y` può essere zero. Il prefisso ha un numero pari di zeri, perciò anche il suffisso deve averne un numero pari. Il suo solo completamento ha tutti i bit uno. Questo è anche il solo completamento di `Z=∅`.

Se `t` è il numero di bersagli distinti e `b` il numero di coppie del secondo tipo, abbiamo eliminato `t` prefissi con residuale vuoto e trovato `b` duplicati aggiuntivi del residuale del prefisso `Z=∅`. Le tre classi di prefissi sono disgiunte per cardinalità, dunque `K(D) ≤ 2^n−t−b`.

Un arco `a→v` garantisce che ognuna delle `n−2` coppie `{v,j}` con `j≠a,v` sia del secondo tipo. Se vi sono almeno due bersagli, ne risultano `t+b≥2+(n−2)=n`. Se il bersaglio è unico, la connessione debole obbliga ogni altro vertice a puntare a tale bersaglio, producendo la stella. Tutte le `n−1` coppie che contengono il centro sono del secondo tipo, perché, per `n≥3`, resta una foglia esterna che punta al centro. In questo caso `t+b=n`.

Per l'unicità quando `n≥4`, due bersagli distinti generano ciascuno una famiglia di `n−2` coppie del secondo tipo. La loro intersezione contiene al più la coppia formata dai due bersagli. Quindi `t+b≥2+2(n−2)−1=2n−3>n`. L'uguaglianza richiede un solo bersaglio.

**Raggiungibilità del limite per la stella.** Sia `c` il centro. Per un prefisso con almeno un bit uno, possono essere zero nel suffisso solo i vertici di `W=Z\{c}`. Ogni sottoinsieme di `W` con cardinalità congrua a `|Z|` modulo due può essere l'insieme degli zeri del suffisso. Per il prefisso tutto zero valgono invece `W=V` e la medesima regola di parità.

Se `|W|≥2`, il residuale ha `2^(|W|−1)≥2` elementi. L'unione degli insiemi degli zeri dei suffissi ammessi recupera `W`, perché per ogni coordinata è possibile includerla rispettando la parità tramite una seconda coordinata. Tutti gli elementi rivelano la stessa parità. Dai dati `(W, parità)` si ricostruisce `Z`: se `W=V`, il prefisso era tutto zero. Negli altri casi le sole alternative sono `Z=W` e `Z=W∪{c}`, che hanno parità opposte.

Con `W={i}` il caso `Z={i}` dà l'unico suffisso con zero in `i`, distinto per ogni foglia. Il caso `Z={i,c}` dà il solo suffisso tutto uno. Con `W=∅`, il caso `Z=∅` dà lo stesso suffisso tutto uno; `Z={c}` dà il residuale vuoto. Le condizioni `n≥3` assicurano che `Z={i,c}` non sia il prefisso tutto zero. Si hanno esattamente un prefisso senza completamenti e `n` prefissi col medesimo residuale tutto uno. Ogni altro prefisso fornisce un residuale distinto. Da `2^n` prefissi restano `2^n−1−(n−1)=2^n−n` residuali non vuoti. ∎

## Rappresentazione e controllo diretto

Per un prefisso qualunque `A`, calcolare `Q=A∪N_D^+(A)` e `h=n−|Q|`. Il residuale è `{Y⊇Q : |Y|≡|A| (mod 2)}`. Per `h≥2`, la coppia `(Q,parità)` identifica univocamente la famiglia di cardinalità almeno due. L'intersezione dei supporti ammessi è `Q` e ogni supporto ha la stessa parità. Per `h=1` si ottiene uno dei due singoletti possibili, per `h=0` il singoletto tutto uno oppure l'insieme vuoto. Le chiavi `slice`, `point` ed `empty` in `experiments/EA_hybrid.py` implementano queste formule. Un secondo calcolo prova tutte le `2^(2n)` coppie, valuta le implicazioni e la parità direttamente, poi confronta le righe della tavola di verità.

Il metodo `unions` raddoppia la lista a ogni vertice aggiungendo la sua riga per OR. Ogni prefisso è visitato una volta. Le due procedure terminano dopo l'esaurimento dei rispettivi domini finiti. La procedura simbolica genera esattamente `2^n` chiavi e ne conserva fino a `2^n`. Con bit vector a `n` bit, si può garantire `O(poly(n) 2^n)` tempo e spazio in bit usando ordinamento e deduplicazione deterministici. Lo script di censimento usa insiemi hash Python su chiavi esattamente confrontate. Il bound temporale pessimista per collisioni hash arbitrarie nello script è `O(poly(n) 4^n)`; il controllo diretto usa fino a `2^n` righe di `2^n` bit. La caratterizzazione matematica e i risultati esatti non dipendono dall'ordine delle tabelle hash. Nella rappresentazione simbolica il numero dei prefissi visitati resta esponenziale.

## Limiti, controesempi e fonti

Per `n=2` l'unico albero orientato a meno di isomorfismo ha tre residuali non vuoti, mentre `2^2−2=2`. Per `n=3` anche la stella con tutti gli archi uscenti raggiunge cinque. I controlli corrispondono a `SAT-CE-03` e `SAT-CE-04`. Il sistema ammette sempre l'assegnazione tutta zero; il risultato quantifica la compilazione di una relazione con parità su un taglio fissato. Una lettura generale in termini di tempo per decidere SAT richiederebbe cambiare modello e provare un nuovo teorema. Le tre barriere classiche non sono superate da questo conteggio.

La larghezza booleana conta unioni di vicinati e i trellis lineari contano stati per parità. Qui le due condizioni si combinano e i singoletti possono coincidere anche fra insiemi imposti diversi. I riferimenti offrono il contesto dei due ingredienti. Una ricerca mirata di lavori sui residuali di parità e implicazioni, OBDD e Boolean-width non stabilisce la priorità del teorema estremale. [Bui-Xuan–Telle–Vatshelle](https://doi.org/10.1016/j.tcs.2011.05.022) · [Kashyap](https://doi.org/10.1137/070691152) · [Bryant](https://doi.org/10.1109/TC.1986.1676819)
