# SAT-06. Ricostruzione indipendente del valore sulla stella suddivisa

**AUD-10-ARM, agente 10, versione 1, 27 novembre 2026.** L'enunciato iniziale SAT-05 chiedeva un massimo sulle orientazioni di alberi diverse dalle stelle entranti. Il valore qui dimostrato è un limite inferiore uniforme per tale massimo. Il confronto con ogni altro albero resta aperto.

Siano $n\ge4$, $c$ il centro, $a$ un vicino del centro, $b$ il vicino privato di $a$ e $L$ le rimanenti $r=n-3$ foglie. Gli archi sono $a\to c$, $b\to a$ e $i\to c$ per ogni $i\in L$. Per ogni prefisso $S$ si consideri la coppia $(F,p)$ dove $F=S\cup N^+(S)$ è l'insieme dei suffissi forzati e $p=|S|\bmod 2$. Si tratta delle coordinate forzate a uno. Le assegnazioni valide del suffisso sono tutti i sovrainsiemi di $F$ con parità $p$.

Fissato $T=S\cap L$, si ha $F\cap L=T$. Per $T$ non vuoto, $c$ è forzato. Il bit di ingresso del centro commuta la parità senza alterare $F$. Sulla coppia $(a,b)$ di uscita si ottengono esattamente 00, 10 e 11. Vi sono sei chiavi. Per $T$ vuoto, in ordine $(c,a,b)$, le chiavi $(F,p)$ sono precisamente $(000,0),(100,1),(110,1),(110,0),(011,1),(111,0),(111,1)$, per ispezione degli otto prefissi. Il caso 011 senza centro forzato proviene dal solo prefisso $\{b\}$: gli archi partono da variabili di ingresso. Due ingressi di peso due che comprendono $b$ impongono entrambi 111. Si ottengono in totale $6(2^r-1)+7=3\cdot2^{n-2}+1$ chiavi.

Quando sono liberi almeno due bit, il residuo contiene almeno due suffissi, la loro intersezione ricostruisce $F$ e ogni suffisso rivela la stessa parità. Un insieme forzato con un solo vertice mancante è realizzabile esattamente quando manca $b$ oppure una foglia ordinaria: sono $r+1=n-2$ casi, ciascuno con entrambe le parità. Se mancasse $a$, il bit forzato $b$ imporrebbe $a$; se mancasse $c$, sarebbe selezionata almeno una delle foglie ordinarie. Per ciascuno dei $n-2$ casi una parità realizza il solo suffisso $F$, diverso per ciascuna foglia, l'altra il solo suffisso $V$. Per $F=V$ si realizzano entrambe le parità, con un'unica riga vuota e una riga $\{V\}$. Di conseguenza

$$K=3\cdot2^{n-2}+1-(n-2)-1=3\cdot2^{n-2}-n+2.$$

La prova è combinatoria. Si accorda con i dati del censimento e con la dimostrazione ricavata separatamente dall'agente 02. Per $n=4$, quando l'omissione di un'unica foglia ordinaria lascia $T$ vuoto, la lista esplicita comprende entrambe le parità di 111 come richiesto.
