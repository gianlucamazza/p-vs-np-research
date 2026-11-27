# Protocollo e gate

L'unità di comunicazione è il record in protocols/claims.json. Il relativo schema JSON Schema 2020-12 richiede ID, ruolo, versione, enunciato, portata, tipo, stato, definizioni, ipotesi, dipendenze, argomento e percorsi della prova, obblighi, controesempi, posizione rispetto alle tre barriere, esperimenti, verifica formale, revisioni e riferimenti. Il testo delle prove resta in file leggibili. Una lista vuota dichiara l'assenza di un elemento nella portata precisa del claim.

| Stato | Evidenza e significato |
| --- | --- |
| PROPOSED, UNDER_REVIEW | Enunciato registrato e obblighi espliciti. |
| EXPERIMENTALLY_SUPPORTED | Output di esperimenti ripetibili e obbligo asintotico ancora aperto. |
| PARTIALLY_PROVEN | Una parte identificata ha una prova; rimane un obbligo esplicito. |
| CONDITIONAL | Premesse non scaricate espresse anche come nodi Assumption; l'implicazione può essere controllata in Lean. |
| COUNTEREXAMPLE_FOUND, REJECTED | Per i record invalidati di questo ciclo il registro richiede testimone presente e arco INVALIDATES collegato proprio a quell'artefatto. |
| FORMALLY_VERIFIED | Dichiarazioni nominative, digest delle sorgenti, replay del kernel e assiomi ammessi. |
| INDEPENDENTLY_AUDITED | Argomento scritto e revisioni identificate. Il campo formal.status distingue una prova nel kernel, un sottoinsieme di lemmi e una dimostrazione su carta. |

**Gate 0.** Il campo scope distingue Millennio, formulazione equivalente, trasferimento, modello ristretto e dominio finito. Per trasferire un risultato occorre una riduzione o un lemma con orientamento e quantificatori espliciti.

**Gate 1.** Lo schema e l'archivio verificano ID univoci, campi, file, tipi, premesse dirette e transitive. Il checker rifiuta cicli e dipendenze invalidate. Gli scambi di ruolo e i quantificatori richiedono anche lettura umana o revisione matematica.

**Gate 2.** Ogni record porta tre analisi. La mappa delle barriere spiega quando una tecnica quantifica su oracoli, costruisce una proprietà naturale o algebrizza. Il mero uso della parola «parità» non giustifica una classificazione.

**Gate 3.** Un revisore riceve l'enunciato prima dei risultati altrui. Dal secondo passaggio si indicizzano i rapporti per claim, con hash del rapporto, della formulazione completa con le prove, e delle basi transitive. Sono impegni d'integrità dei contenuti; l'identità personale del revisore richiederebbe firme esterne.

**Gate 4.** L'orchestratore ricalcola i risultati esatti e ne verifica la corrispondenza. Tempi, memoria e carico della macchina sono osservazioni contestuali. Il benchmark SAT verifica solo le misure strutturali stabili quando viene ricalcolato.

**Gate 5.** Installazione Lean fissata tramite SHA-256, pacchetti bloccati per commit, riscontro delle sorgenti e ripetizione delle dichiarazioni dal kernel vuoto a trust 0. Sono consentiti gli assiomi standard indicati nel manifesto formale. I controlli negativi esercitano aritmetica falsa, tipo impossibile, assioma estraneo e placeholder. Il risultato di ogni dichiarazione è in formal/verification/results.json; le premesse dopo i quantificatori rimangono visibili nel tipo.

**Gate 6.** I revisori ricostruiscono i punti critici, anche con Lean Init e con un censimento C++ scritto senza importare gli algoritmi degli autori. I record con lo stato indipendente sono collegati ai relativi rapporti, incluse eventuali eccezioni di paternità.

**Gate 7.** Un record con scope millennium deve soddisfare anche il controllo indipendente del tipo esatto. Le polarità sono vincolate agli ID riservati. Occorrono due rapporti distinti da soggetti diversi dall'autore, impegni sulla polarità e sulla prova, nessun obbligo aperto e una base formalmente scaricata. Il gate costruisce con Lean un termine chiuso di PvsNP.PEqualsNP oppure della sua negazione e verifica l'ancoraggio delle definizioni del modello. Per l'equivalenza con Cook occorre inoltre l'audit semantico del modello e delle traduzioni. Nel ciclo 001 non esiste alcun contratto di accettazione finale. [Implementazione](../validators/final_gate.py)

Gli strumenti identificano contraddizioni codificate nel grafo, discrepanze di assiomi, modifiche dei soggetti revisionati e dipendenze omesse rispetto al contratto dichiarato. Un'assunzione nascosta solo nel testo può sfuggire: per questo si conservano ricostruzioni indipendenti e si controlla il tipo esatto nel kernel. I testi di revisioni e agenti sono input al processo, senza autorità per alterare il risultato di un checker.
