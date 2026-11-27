# Audit conclusivo di SAT-04, MC-CENSUS-2 e PC-TRACE

Revisore A07, versione 1.0, ciclo del 27 novembre 2026. Questo supplemento riguarda le versioni dei manufatti indicate in fondo e conserva le precedenti revisioni firmate.

## SAT-04. Massimo e classificazione formali

Ho confrontato gli enunciati di HybridStar e HybridCount con la definizione informale e scritto due ulteriori specializzazioni alle coordinate originali $V=\operatorname{Fin}(n)$. Nel formalismo Row, per i supporti selezionati $x,y$, valgono $x\subseteq y$, tutte le implicazioni $u\in x\Rightarrow v\in y$ sugli archi e la parità delle cardinalità. Il costrutto selectedLive forma l'immagine di tutti i prefissi nell'insieme dei corrispondenti linguaggi di suffisso e rimuove il linguaggio vuoto. Conta quindi esattamente la quantità $K(D)$ dell'enunciato.

* **Massimo**, per $n\ge3$. Per qualunque centro $c$, exact_maximum costruisce la stella entrante senza cappi, ne dimostra la connessione debole, stabilisce $K(\mathrm{stella}_c)+n=2^n$ e dimostra $K(D)\le K(\mathrm{stella}_c)$ per ogni relazione debolmente connessa sullo stesso insieme. Il centro è un vertice qualsiasi di un insieme con almeno tre elementi. La disuguaglianza vale anche se si ammettono cappi, che non aggiungono vincoli oltre a quelli diagonali. Nessuna ipotesi assume un conteggio di casi o l'esistenza di un estremizzatore.
* **Rigidità**, per $n\ge4$. Per un digrafo debolmente connesso senza cappi, loopless_equality_iff stabilisce $K(D)+n=2^n$ se e solo se esiste $c$ tale che la relazione degli archi sia proprio la stella entrante di centro $c$. L'uguaglianza è tra relazioni su vertici etichettati e implica l'unicità a meno di isomorfismo. Entrambe le direzioni degli archi fra due vertici sono inizialmente ammesse. Il precedente rigetto del caso di unicità a $n=3$ coincide con il limite inferiore sul numero dei vertici del teorema.

**Verifica della scelta dei rappresentanti.** Indico con $h,k$ i vertici assenti, rispettivamente, nel prefisso e nel suffisso. Per la stella, i buchi del suffisso sono esattamente i sottoinsiemi della medesima parità entro $h$ se $h=V$, entro $h\setminus\{c\}$ altrimenti. Si scartano i prefissi $\{c,j\}$ al variare di $j$, incluso il caso singoletto $j=c$. Per un prefisso conservato con $c\in h\ne V$ rimangono almeno due buchi diversi dal centro. Per realizzare un dato buco in un suffisso accettabile si può eliminarne un altro e compensare la parità. Negli altri casi basta il suffisso $h$. L'unione dei buchi effettivamente realizzati ricostruisce l'insieme permesso, e la parità di un qualunque suffisso ammesso ricostruisce quella del prefisso. Questi dati recuperano $h$ univocamente. I prefissi conservati danno perciò linguaggi non vuoti distinti. Per il limite inferiore basta che i prefissi esclusi siano al più $n$; il limite superiore indipendente chiude l'uguaglianza. Il complemento di prefissi e suffissi rispetta il conteggio per il lemma selected_card. Non ho trovato ipotesi aggiuntive sul grafo.

Ho compilato le mie due specializzazioni con Lean 4.19.0 e ispezionato gli assiomi di entrambi i teoremi principali. La lista, per ciascuno, è propext, Classical.choice e Quot.sound. Un replay indipendente eseguito col kernel del progetto, a partire da queste due sole radici, ha ricontrollato 3.894 dichiarazioni transitive. Il controllo negativo sul termine di tipo sbagliato è stato respinto con declTypeMismatch. Il replay usa la stessa implementazione del kernel del controllo primario. [Specializzazioni controllate](07-final.lean) · [Teoremi sulla stella](../formal/lean/PvsNP/HybridStar.lean) · [Conteggio e connessione](../formal/lean/PvsNP/HybridCount.lean)

## MC-CENSUS-2. Minimi NOR su due ingressi

Ho enumerato separatamente tutti i programmi fisici da zero a cinque porte, compresi i programmi con fili semanticamente duplicati e le porte che riusano lo stesso ingresso due volte. Per ogni porta ho usato coppie **non ordinate di indici dei fili**, giustificato dalla commutatività di NOR. Ciascun filo è rappresentato come sottoinsieme dei quattro ingressi e la porta restituisce l'insieme universo privato dei due insiemi genitori. Non ho usato la ricerca in ampiezza, le sue chiavi, le operazioni sugli interi o le transizioni del codice degli autori. La codifica in maschere decimali è applicata al termine per il confronto. Ho rivalutato inoltre ciascuno dei sedici circuiti testimone archiviati.

| Numero di porte | Programmi fisici nel controllo A07 | Maschere che richiedono esattamente quel numero di porte |
| ---: | ---: | --- |
| 0 | 1 | 0, 10, 12, 15 |
| 1 | 10 | 1, 3, 5 |
| 2 | 150 | 2, 4, 14 |
| 3 | 3.150 | 8, 11, 13 |
| 4 | 88.200 | 7, 9 |
| 5 | 3.175.200 | 6 |

Con $4+i$ fili disponibili la porta successiva ammette $(4+i)(5+i)/2$ coppie. Questo riproduce analiticamente la colonna dei programmi. Ogni circuito aciclico si può ordinare topologicamente. Se l'uscita è un filo precedente all'ultima porta, troncare lì il programma preserva la funzione e non aumenta la taglia. Tutte le sedici funzioni appaiono entro cinque porte, il che completa il calcolo dei minimi nel modello dichiarato. La maschera 6 è XOR e la maschera 9 è XNOR. I rispettivi minimi sono cinque e quattro con fili gratuiti $x,y,0,1$, fan-out illimitato e NOR binario. Confrontare queste taglie con altri costi, basi o arità richiederebbe un'altra prova. [Programma di verifica A07](07-final-check.py) · [Censimento e testimoni](../benchmarks/MC_results.json)

## PC-TRACE. Conteggio esatto sul ciclo

Per $b\in\{0,1\}$ l'azione su uno stato $s$ è $s\mapsto s\oplus b$. Componendo due azioni si ottiene $s\mapsto s\oplus b\oplus c$, quindi anche le rispettive matrici di permutazione soddisfano $M_bM_c=M_{b\oplus c}$. Lungo un ciclo con punto iniziale fissato, una scelta del bit iniziale determina tutti i bit successivi. La chiusura equivale al fatto che il bit iniziale sia un punto fisso del prodotto. La traccia intera conta proprio questi punti fissi, due per l'identità e zero per la trasposizione. Questo conteggio è per le assegnazioni dei vertici etichettati, senza quozientare per rotazioni o per il complemento globale.

Il mio controllo ha enumerato i 504 vettori di segni su cicli semplici da tre a otto vertici. Per ciascuno ha verificato tutte le assegnazioni direttamente e ha composto separatamente le due traiettorie dei possibili bit iniziali. Il confronto è riuscito in ogni caso. In totale 252 segnature hanno traccia zero e 252 traccia due. La prova per ogni $n\ge3$ deriva dalla composizione delle permutazioni e dalla chiusura del ciclo. L'algoritmo a singola scansione conserva solo la permutazione su due stati. [Dimostrazione della traccia](../proofs/methods.md) · [Codice verificato](../experiments/matrix_cycle.py)

## Riproduzione e versioni

Dalla radice del repository, con la toolchain fissata disponibile nel PATH:

~~~sh
python3 reviews/07-final-check.py
python3 experiments/MC_census.py --check
python3 experiments/matrix_cycle.py --check
(cd formal/lean && lake env lean -DwarningAsError=true ../../reviews/07-final.lean)
(cd formal/lean && lake env lean --run ../verification/KernelReplay.lean PvsNP.Hybrid.exact_maximum PvsNP.Hybrid.loopless_equality_iff)
~~~

| Manufatto autore esaminato | SHA-256 |
| --- | --- |
| HybridStar.lean | 6e3e66caa5f0d865125d870548b716a6712a2f96920dd913e9fc207dbb9166bc |
| HybridCount.lean | 48717914a259838a3bea725a993e47a1554e7384879109b44ecdcb364dbbe878 |
| MC_census.py | 8e910d1128a613906f0cdc190087d38b02d0d8f0d22fc6a71ab1b1111d3ed75a |
| MC-census.md | a2f67d716563d26bca4550f2a156c1ab88c6a30c86964d62e0a283a1bac2f5da |
| matrix_cycle.py | 9e833ead01900908799ea85c1aec4d21eac7b5b09122212068b78bdd8da46c85 |
| methods.md | a7e24c8a96b7f1318b30823bdca3f6fd0a92ae672b8a50e3db84c572e8b8583b |

**Esito.** SAT-04 ha una prova Lean completa dell'estremo e della rigidità nel suo modello. MC-CENSUS-2 è un censimento finito esatto riprodotto indipendentemente. PC-TRACE ha una dimostrazione generale su carta e un riscontro finito riprodotto indipendentemente. L'audit non attribuisce a questi risultati alcuna separazione o uguaglianza tra P e NP.
