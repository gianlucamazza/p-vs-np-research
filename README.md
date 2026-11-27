# p-vs-np-research

Programma riproducibile di ricerca su P contro NP. **Il problema resta aperto.** Il primo ciclo ha dimostrato e formalizzato un teorema estremale su una famiglia di funzioni booleane, ha sottoposto ad audit due percorsi combinatori indipendenti e ha archiviato gli insuccessi con i rispettivi testimoni.

| Per iniziare | Contenuto |
| --- | --- |
| [Stato della ricerca](RESEARCH_STATUS.md) | Risultato più forte, censimenti, controlli, limiti e classificazione del ciclo. |
| [Rapporto in PDF](reports/P_vs_NP_rapporto.pdf) | Sintesi autonoma in italiano con teorema, dimostrazione, dati e obblighi successivi. |
| [Nota matematica su SAT-04](reports/nota-di-ricerca.md) | Enunciato e dimostrazione leggibile del massimo 2ⁿ−n e del caso di uguaglianza. |
| [Obblighi aperti](ROADMAP.md) | Secondo massimo, 3-tree, modelli generali, riduzioni e formalizzazione. |
| [Statuto](RESEARCH_CHARTER.md) e [ruoli](agents/roles.md) | Obiettivo, condizioni di arresto, autori, revisori, indipendenza e budget. |
| [Problema e modello](definitions/problem.md) | Definizioni di Cook, costi in bit, uniformità e obiettivi equivalenti. |
| [Letteratura](REFERENCES.md) e [barriere](literature/barriers.md) | 36 riferimenti, dati editoriali, ipotesi e applicabilità. |
| [Registro dei claim](protocols/claims.json) e [grafo](knowledge-graph/graph.json) | Stati, prove, ipotesi, dipendenze tipate e collegamenti ai testimoni. |
| [Controllo Lean](formal/verification/README.md) e [audit finale](reviews/07-final.md) | 43 teoremi nominativi, audit degli assiomi, verifiche indipendenti e controlli negativi. |
| [Esecuzione del ciclo](reports/cycle-run.json) | Job effettivamente eseguiti, codici d'uscita, tempi e impronte degli output. |

## Riprodurre il ciclo

Su Linux x86-64 usare CPython 3.12.14, un compilatore C++17, Git, curl, tar e zstd. I dati, gli algoritmi e le prove sono nel checkout. La prima installazione accede alle dipendenze; la cache di compilazione è esclusa dalla distribuzione.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements.lock
bash formal/verification/install-lean.sh "$PWD/.run/toolchains"
export PATH="$PWD/.run/toolchains/lean-4.19.0-linux/bin:$PATH"
(cd formal/lean && lake exe cache get Mathlib.Data.Fintype.BigOperators Mathlib.Data.Fintype.Powerset Mathlib.Logic.Relation)
python orchestrator/run.py --full
```

Il runner controlla l'integrità prima di eseguire gli altri job, rifiuta piani ciclici, registra errori e blocca i dipendenti. Un errore produce exit code diverso da zero. La receipt di ogni esecuzione ha un nome univoco in .run/. Il profilo standard esegue tutti i controlli salvo i due censimenti estesi sulle forme di alberi. Per il solo replay della prova usare `python formal/verification/check.py` dalla radice dopo l'installazione. Per le sole verifiche di file si può usare `python validators/integrity.py` con la libreria standard.

La versione distribuita comprende la storia Git. Dopo l'estrazione si può verificare il checkout con `git status --short` e ispezionare la versione con `git log -1`. Il workflow in .github/workflows/verify.yml ripete il profilo completo su Ubuntu. Il verbale incluso proviene dall'esecuzione locale.

## Lettura dei risultati

I tempi e i picchi di allocazione nei benchmark descrivono questa macchina. I conteggi esatti e gli output canonici si confrontano separatamente. Un risultato per la larghezza di una rappresentazione, la verifica di un certificato o una ricerca esaustiva a numero fissato di variabili ha la portata indicata nel suo record. Il registro invalidato è parte della consegna. [Protocollo dei gate](protocols/README.md) · [Tentativi falliti](literature/failure-ledger.md)
