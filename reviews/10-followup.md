# Conclusione della formalizzazione di SAT-04

**AUD-10-FORMAL, agente 10, versione 1, 27 novembre 2026.** In questa fase l'agente 10 è l'autore di HybridCount.lean e HybridStar.lean. Gli agenti 07 e 09 hanno il compito di revisione indipendente di questi file. Il verbale 10-stage2.md fotografa la fase precedente al loro sviluppo; gli obblighi Lean sul conteggio e sul raggiungimento del massimo che vi sono registrati risultano ora chiusi.

| Enunciato Lean | Risultato |
| --- | --- |
| PvsNP.Hybrid.live_plus_losses_le | La cardinalità dei linguaggi non vuoti, più i singoli bersagli e le coppie che ricevono un arco dall'esterno, è al più $2^n$. L'insieme delle righe non vuote è un'immagine finita deduplicata. |
| PvsNP.Hybrid.two_target_bound | Due bersagli distinti implicano $K+2n\le 2^n+3$. I due insiemi di coppie in collisione hanno intersezione di taglia al più uno. |
| PvsNP.Hybrid.selected_card | Il complemento simultaneo sui supporti del prefisso e del suffisso conserva il numero esatto di linguaggi residui distinti e non vuoti. |
| PvsNP.Hybrid.connected_upper | Per ogni digrafo debolmente connesso con $n\ge3$, $(K+n)\le 2^n$, calcolando $K$ sulla relazione originaria delle variabili selezionate. La connessione è la raggiungibilità tramite cammini non orientati sulla relazione degli archi. |
| PvsNP.Hybrid.star_lower | Sulla stella entrante si tengono tutti i prefissi tranne i candidati con insieme di zeri $\{c,j\}$, incluso $j=c$. Ogni prefisso conservato ha un residuo non vuoto distinto. Il kernel verifica il recupero delle coordinate e della parità. |
| PvsNP.Hybrid.exact_maximum | Una stella entrante è debolmente connessa, priva di cappi e raggiunge $K+n=2^n$ per $n\ge3$. Il suo valore domina quello di ogni digrafo debolmente connesso sullo stesso insieme di vertici. |
| PvsNP.Hybrid.loopless_equality_iff | Per un digrafo debolmente connesso privo di cappi con $n\ge4$, l'uguaglianza vale se e solo se esiste un centro $c$ per cui l'intera relazione di archi è la stella entrante di centro $c$. Sono possibili, nel dominio del teorema, gli archi antiparalleli. |

L'agente 10 ha eseguito la compilazione di ciascun sorgente con Lean 4.19.0 e Mathlib c44e0c8ee63ca166450922a373c7409c5d26b00b. L'agente 09 ha ricostruito lo stesso sorgente finale in un secondo checkout. L'inventario degli assiomi e il replay transitivo compaiono nel verbale di verifica formale del programma. Il teorema impiega il taglio fisso $X\mid Y$, le implicazioni diagonali e degli archi, la parità dei supporti e l'esclusione della riga vuota. Tutta la famiglia è soddisfatta dai due supporti vuoti. Il risultato non decide P contro NP.

I digest SHA-256 del sorgente finale sono

    48717914a259838a3bea725a993e47a1554e7384879109b44ecdcb364dbbe878  formal/lean/PvsNP/HybridCount.lean
    6e3e66caa5f0d865125d870548b716a6712a2f96920dd913e9fc207dbb9166bc  formal/lean/PvsNP/HybridStar.lean

Il conteggio sul braccio suddiviso SAT-06 è documentato separatamente in 10-arm.md. La congettura SAT-05 sul massimo di tutti gli alberi orientati diversi dalla stella entrante resta aperta.
