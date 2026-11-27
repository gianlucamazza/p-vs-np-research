# MC-CENSUS-2 · Censimento NOR esatto a due ingressi

Versione 1.0.0, ruolo A01 per il percorso C. Si considera una sottoclasse finita di istanze di minimizzazione circuitale. La base e la misura sono parte dell’enunciato. Quattro fili gratuiti portano x, y, 0, 1. Ogni altro filo è il NOR binario di due fili precedenti, che possono coincidere. Il fan-out è illimitato, l’uscita è un singolo filo e la taglia è il **numero totale di porte**. La profondità del circuito non è la misura usata. La tavola è codificata sui quattro bit di peso crescente associati alle righe 00, 01, 10, 11. [Problema generale MCSP](https://www2.cs.sfu.ca/~kabanets/Research/circuit.html)

| Numero minimo di porte | Maschere decimali delle funzioni | Numero di funzioni |
|---:|---|---:|
| 0 | 0, 10, 12, 15 | 4 |
| 1 | 1, 3, 5 | 3 |
| 2 | 2, 4, 14 | 3 |
| 3 | 8, 11, 13 | 3 |
| 4 | 7, 9 | 2 |
| 5 | 6 | 1 |

## Perché la ricerca fornisce i minimi

1. Dopo un prefisso topologicamente ordinato l’insieme S delle tavole disponibili determina tutti i segnali aggiungibili. Ogni nuova porta produce NOR(a,b) per a,b in S. Due prefissi che offrono le stesse tavole sono intercambiabili per qualsiasi suffisso, perché i fili possono essere riutilizzati senza limite.
2. Se una porta riproduce un segnale già disponibile, si possono reindirizzare tutti i suoi usi verso il filo precedente ed eliminarla. Si può quindi scegliere un circuito minimo che a ogni passo aumenta di uno la cardinalità di S.
3. La ricerca in ampiezza parte da S = {12,10,0,15}. A ogni livello visita ogni coppia non ordinata con ripetizione e conserva un programma testimone per ciascun nuovo insieme. Per induzione, a livello d raggiunge tutti gli insiemi ottenibili con d porte che producono segnali nuovi. Il primo livello in cui appare un segnale fornisce la sua taglia minima. I sei livelli completati hanno rispettivamente 1, 3, 8, 19, 32 e 49 insiemi.
4. I sedici circuiti salvati vengono rivalutati sui quattro ingressi direttamente con operazioni booleane. Le etichette dei fili devono essere precedenti alla porta che li legge. Ad esempio il circuito trovato per la maschera 9, XNOR, usa quattro porte. La negazione della sua uscita con una quinta porta fornisce la maschera 6, XOR.

## Controllo esaustivo alternativo

Un secondo algoritmo mantiene tutti i fili come una sequenza. Esplora ogni coppia **ordinata** di indici, inclusi gli ingressi identici, le due permutazioni e i programmi che calcolano due volte lo stesso segnale. A partire da 4 fili, un programma di d porte ha ∏_{j=0}^{d−1}(4+j)² possibili descrizioni se si fissa la convenzione che l’ultima porta è l’uscita. Se un programma restituisce un filo precedente, basta troncarlo dopo il calcolo di quel filo. L’unione dei risultati di tutte le taglie ≤d copre quindi tutte le uscite ammesse dal modello.

Il codice ha visitato 1 prefisso vuoto, 16 programmi con una porta, 400 con due, 14 400 con tre e 705 600 con quattro. Tutti i livelli fino a quattro coincidono con le previsioni della ricerca per insiemi. A quattro porte manca soltanto la maschera 6 e il suo testimone a cinque conclude il censimento. I due cammini di calcolo usano rappresentazioni e transizioni differenti, scritte nello stesso modulo dallo stesso autore. L’artefatto contiene anche le tavole binarie e ogni collegamento dei testimoni.

## Riproduzione

Il controllo si esegue dalla radice con Python 3 e la sola libreria standard.

```sh
python experiments/MC_census.py --check
```

L’esecuzione confronta l’intero documento rigenerato con [il censimento archiviato](../benchmarks/MC_results.json). Per ottenere il JSON su stdout usare lo stesso comando senza opzioni. [Implementazione](../experiments/MC_census.py)

La base NOR completa e il limite di due ingressi rendono finito il dominio. La classificazione decide tutte le 16 tavole in questa base. La crescita in arità, la durezza di MCSP standard e i limiti asintotici per circuiti generali restano questioni distinte. Estendendo la procedura, la tavola di una funzione su n ingressi ha 2ⁿ bit e l’universo dei segnali ha 2^(2ⁿ) elementi. Questa enumerazione non costituisce un algoritmo polinomiale per MCSP.
