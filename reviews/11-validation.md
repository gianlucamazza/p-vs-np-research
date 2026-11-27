# A11 · Audit avversariale del registro e dell'orchestratore

**Oggetto.** Ho esercitato il codice della pipeline con copie di dati in directory temporanee. I controlli matematici indipendenti e le prove degli autori appartengono agli altri rapporti. In questo audit un rifiuto valido richiede il motivo previsto. Un compilatore assente o un'importazione fallita non valgono come confutazione di un termine Lean.

## Mutazioni riprodotte

| Mutazione o controllo | Criterio |
| --- | --- |
| Identificatore duplicato, testo riciclato con maiuscole diverse, stato estraneo allo schema | Rifiuto prima dell'accettazione del registro |
| Dipendenza mancante, ciclo che passa per una definizione | Rifiuto del grafo |
| Assunzione presente solo in una dipendenza transitiva | Rifiuto; dichiarazione esplicita e arco corrispondente ripristinano il registro valido |
| Dipendenza da congettura confutata; testimone di un altro risultato | Rifiuto del risultato dipendente o del collegamento errato |
| Promozione sperimentale collegata a un altro esperimento | Rifiuto dell'evidenza non pertinente |
| Prova senza revisore, autore come revisore, report sostituito dopo la verifica | Rifiuto della promozione |
| Enunciato cambiato dopo il signoff o nuova prova allo stesso percorso | Cambia l'impronta del soggetto e scade la revisione |
| Dichiarazione assente o assioma non ammesso | Rifiuto dello stato kernel |
| Chiave aggiunta al contratto del Millennio senza i termini richiesti | Rifiuto del contratto |
| Premessa esterna usata come lemma non provato, perfino con due report distinti | Rifiuto prima del replay finale |
| Riscrittura di PEqualsNP come True | L'impronta del modello non corrisponde più |
| Uso di PvsNP.p_subset_np per l'uguaglianza e, separatamente, per la sua negazione | Due autentici errori di tipo del Lean installato |
| Ciclo in un piano anche se contiene un predecessore destinato a fallire | Nessun job deve partire prima del rifiuto strutturale |
| Processo termina con codice 17 o supera il tempo assegnato | Fallimento propagato ai discendenti; ramo indipendente completato |
| File di release modificato, mancante, aggiunto o sostituito con un link simbolico | Verifica integrità fallita |

Nel primo passaggio 5 dei 27 test hanno esposto difetti effettivi. I difetti riguardavano l'ordine del controllo DAG, il contratto vuoto per una promozione finale, l'asserzione sperimentale con evidenza diversa, il testimone non pertinente e il riutilizzo della revisione dopo la modifica dell'enunciato.

Dopo le correzioni è stato aggiunto un controllo su una definizione transitiva modificata e uno sull’etichetta di un assioma con identificatore valido. Con Lean 4.19.0 nel PATH la suite ha superato tutti i 29 test in 2,721 secondi su questa macchina. Entrambi i tentativi di riutilizzare la sola inclusione P⊆NP sono stati sottoposti al compilatore Lean.

Sul registro di consegna il controllo positivo ha letto **37 claim, 135 nodi e 219 archi**. Quattro copie in memoria sono state poi respinte per motivi distinti: un ciclo tra F-HCOUNT e F-HYBRID, la promozione di SAT-05 senza termine verificato, un nuovo enunciato PC-PORT2 sotto un vecchio signoff e la promozione di PNP-SEPARATE con obblighi aperti. Il test riproducibile `PublishedRegistryMutations` controlla il caso positivo e quattro mutazioni sul registro effettivo. La suite finale ha superato **30 test su 30**, in 3,516 secondi con il toolchain fissato.

## Contratto per un eventuale risultato completo

Il registro odierno mantiene vuoto il dizionario dei contratti finali. Un contratto futuro associa a un claim una polarità `P=NP` o `P!=NP`, il nome completo della dichiarazione Lean e due revisioni distinte. `subject_digest` applica SHA-256 a JSON canonico UTF-8 contenente i campi matematici del claim e i digest dei file di prova, esperimento, controesempio e verifica formale che vi compaiono. I campi `reviews` e `status` restano fuori dal digest per permettere l'aggiunta di signoff e la promozione del record certificato. La revisione stessa ha un digest separato. Il campo `bases` sigilla inoltre i nodi della chiusura dimostrativa transitiva, i relativi sorgenti locali e i record dei claim antenati. Il campo `reviewed_subject_sha256` lega ogni identità di revisore al digest della serializzazione JSON compatta di `[claim_id, goal, theorem, subject_digest, basis_digest]`.

Le premesse dimostrative devono essere definite o provate localmente con dipendenze chiuse e verificate. Il gate ricalcola il controllo formale del pacchetto e chiede a Lean di costruire il termine chiuso `@nome_della_dichiarazione` con esattamente il tipo `PvsNP.PEqualsNP` oppure `¬ PvsNP.PEqualsNP`. La seconda ispezione degli assiomi riguarda il termine tipato finale. La porzione di sorgente che definisce modello e classi nel modulo Machines è ancorata a un digest controllato. Una modifica a quelle semantiche richiede una nuova verifica di fedeltà al problema.

I digest fissano la versione degli oggetti esaminati. L'autenticità dell'identità dei revisori dipende dalla provenienza della conversazione e dai controlli di accesso al repository. Il software può scoprire un'assunzione non propagata se compare nel grafo o nella chiusura formale. Il riconoscimento di una premessa omessa da tutta la prosa, della corretta interpretazione di un enunciato e dell'eventuale priorità bibliografica resta un compito matematico.

Riproduzione da root con il toolchain fissato nel PATH e PvsNP già compilato.

```sh
python3 -m unittest discover -s tests -v
```
