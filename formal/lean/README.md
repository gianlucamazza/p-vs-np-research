# Modello formale

Il linguaggio di ingresso è un predicato su liste di bit. Una macchina ha un insieme finito di stati, un alfabeto finito con bianco, due simboli di ingresso ed eventuali simboli di lavoro, una testina e un nastro bilateralmente infinito. Il nastro contiene il primo bit alla posizione zero e bianchi fuori dall'ingresso. Una mossa legge una cella, scrive una cella, sposta la testina di al più una posizione, cambia stato ed eventualmente emette un bit su un flusso di sola scrittura. Accettazione e rifiuto sono stati assorbenti. La rappresentazione come funzione da interi a simboli dà la semantica del nastro. La tabella di transizione riceve soltanto stato, simbolo locale e scelta.

Il dominio delle scelte è un singoletto per le DTM e l'insieme dei due bit per le NTM. I rispettivi domini e codomini della tabella sono finiti. Ogni tabella si codifica finitamente, anche quando la semantica la rappresenta come una funzione matematica. La stessa tabella e lo stesso orologio devono funzionare per ogni ingresso. L'orologio polinomiale ha forma `c · (n+1)^k`, dove `n` è esattamente il numero di bit di ingresso. Tempo e spazio riguardano il caso peggiore.

| Definizione | Significato controllato da Lean |
| --- | --- |
| `InP`, `InEXP` | DTM totale. Al termine del tempo assegnato lo stato è di arresto e l'accettazione equivale all'appartenenza. Per EXP il limite è `2^(c · (n+1)^k)`. |
| `InNP`, `InCoNP` | Ogni ramo si arresta entro il limite polinomiale. L'appartenenza equivale all'esistenza di un ramo accettante. coNP applica NP al complemento. `finite_branch_iff` sostituisce ogni sequenza di scelte con un certificato finito della lunghezza esatta dell'orologio. |
| `InPSPACE` | DTM totale con distanza della testina dall'origine sempre limitata da un polinomio. Dall'origine, una camminata fra celle adiacenti che resti a distanza al più s visita al più 2s+1 celle. In senso inverso, raggiungere distanza d richiede almeno d+1 celle visitate. Il flusso di uscita non è leggibile e può essere ignorato da un decidente. |
| `ManyOne`, `NPHard`, `NPComplete` | Un trasduttore deterministico totale produce esplicitamente una parola, entro il limite polinomiale, preservando le risposte sì/no. Le definizioni di durezza e completezza quantificano sui linguaggi. |
| `PEqualsNP` | Per ogni linguaggio binario, appartenenza a P se e solo se appartenenza a NP. |

## Corrispondenza tra sorgenti e obiettivi

| Modulo | Risultati e portata |
| --- | --- |
| `Machines` | Invarianza per prefissi di scelte, equivalenza con certificati finiti, lunghezza emessa ≤ tempo, inclusione P ⊆ NP per immersione delle DTM nelle NTM. La macchina immersa conserva l'intera configurazione, per ogni tempo e sequenza di scelte. |
| `Resources` | Assorbimento dopo l'arresto, distanza della testina ≤ numero di passi, inclusioni P ⊆ PSPACE e P ⊆ EXP in questo modello. |
| `Reductions` | Una riduzione e un decidente per il bersaglio danno due computazioni uniformi con arresto, risposta corretta per il linguaggio sorgente e limite polinomiale esplicito che copre entrambi gli orologi e una copia dei bit intermedi. |
| `Equality` | Due clausole per indice esprimono l'uguaglianza di blocchi di n bit. Ogni prefisso distinto richiede uno stato distinto se la continuazione deve rispondere esattamente a ogni suffisso. Il teorema conta gli stati raggiungibili e dà il limite anche per un flusso a una passata. Una rappresentazione con 2^n stati raggiunge il limite al taglio. |
| `Hybrid` | Equivalenza fra la relazione su indici selezionati e sui loro complementi. Provate le condizioni locali che danno righe vuote o il solo suffisso senza lacune. |
| `HybridCount` | Per n ≥ 3 e grafo debolmente connesso, il numero R di linguaggi residui distinti non vuoti soddisfa R+n ≤ 2^n. Per n ≥ 4 l’uguaglianza implica che, fuori dalla diagonale, gli archi formano una stella entrante. |
| `HybridStar` | Per n ≥ 3 una stella entrante raggiunge R = 2^n − n. Per n ≥ 4 un grafo debolmente connesso senza cappi raggiunge il massimo se e solo se tutti gli archi formano una stella entrante su uno dei suoi vertici. |
| `Resolution` | Validità semantica per induzione su una derivazione della risoluzione proposizionale. La derivazione della clausola vuota implica insoddisfacibilità. |

### Trasferimento delle riduzioni

Siano `p(n) = c(n+1)^k` e `q(n) = d(n+1)^j`. Il trasduttore produce al più `m ≤ p(n)` bit. Il lemma `sequence_bound` dimostra per ogni `n,m` ammissibile che

```text
p(n) + m + q(m) ≤ (2c + d(c+1)^j) (n+1)^(k(j+1)).
```

`reduction_pipeline` applica questo limite alle due computazioni concrete. Il passaggio dal modello a due fasi a una singola tabella di transizione a un nastro richiede un costruttore di macchine e la relativa simulazione. `complete_criterion` espone questa proprietà come parametro `ReductionClosure`. Il criterio di completezza nel teorema è quindi condizionale. La prova di Cook–Levin e le simulazioni fra questa codifica e quelle di Cook sono dipendenze matematiche esterne del quadro generale. Il relativo lavoro Isabelle/HOL è citato in `../../REFERENCES.md`.

## Controllo

Dalla radice del repository, `python3 formal/verification/check.py` confronta il risultato ottenuto con l'evidenza archiviata. Versioni, installazione e controlli negativi sono descritti in `../verification/README.md`.
