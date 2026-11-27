# Riproduzione e audit logico

Il controllo primario usa Lean 4.19.0 e Mathlib 4.19.0 su Linux x86-64. I commit di tutti i pacchetti sono fissati in `../lean/lake-manifest.json`. Le dipendenze esterne si scaricano al primo avvio. Python usa solo la libreria standard per questo controllo.

| Artefatto usato | Identificativo immutabile |
| --- | --- |
| Lean, commit | `6caaee842e9495688c1567e78c0e68dbb96942aa` |
| Archivio Lean Linux x86-64, SHA-256 calcolato sul download | `6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe` |
| Mathlib, commit | `c44e0c8ee63ca166450922a373c7409c5d26b00b` |

Da una shell Bash nella radice del repository, con Git, curl, tar e zstd disponibili, si può scegliere una directory esterna per i tool.

```bash
pnp_tools="$(mktemp -d)"
bash formal/verification/install-lean.sh "$pnp_tools"
export PATH="$pnp_tools/lean-4.19.0-linux/bin:$PATH"
(cd formal/lean && lake exe cache get Mathlib.Data.Fintype.BigOperators Mathlib.Data.Fintype.Powerset Mathlib.Logic.Relation)
python3 formal/verification/check.py
```

Un'installazione esistente di Lean con la stessa versione e revisione può eseguire gli ultimi due comandi. Il target di cache acquisisce i moduli Mathlib effettivamente importati. Le versioni risultanti dei repository delle dipendenze e le modifiche dei file tracciati vengono controllate dal runner. Le versioni upstream sono consultabili nelle [release di Lean](https://github.com/leanprover/lean4/releases/tag/v4.19.0) e nel [commit di Mathlib](https://github.com/leanprover-community/mathlib4/tree/c44e0c8ee63ca166450922a373c7409c5d26b00b).

## Cosa viene controllato

1. Lake compila l'intero modulo `PvsNP`. L'inventario dei file sorgente deve coincidere con gli import del modulo radice. Ogni teorema pubblico dichiarato nella sintassi del progetto compare nella lista dei teoremi controllati.
2. `#print axioms` viene eseguito su ciascun teorema. Il risultato deve coincidere con il record per quel nome in `results.json`. Gli unici assiomi ammessi sono estensionalità proposizionale (`propext`), scelta classica (`Classical.choice`) e principio di uguaglianza per quozienti (`Quot.sound`). Per i teoremi che non ne dipendono la lista è vuota.
3. `KernelReplay.lean` carica i termini già elaborati e calcola la chiusura transitiva delle dichiarazioni presenti nei loro tipi e valori. Include costruttori e membri delle famiglie induttive. Esclude codice unsafe, parziale o assiomi esterni alla lista. Raggruppa le dichiarazioni per modulo in ordine di importazione. Il kernel ricontrolla i termini in un ambiente inizialmente vuoto, con trust level 0. La distinzione fra moduli preserva i nomi privati locali. Il replay usa la stessa implementazione del kernel Lean. Il revisore indipendente ha un rapporto separato in `../../reviews/`.
4. Il controllo negativo passa direttamente al kernel un termine con tipo dichiarato `False` e corpo `True.intro`. Il kernel deve restituire precisamente `declTypeMismatch`. L'elaboratore deve inoltre rifiutare la prova per riflessività di `0 = 1`. Due fixture ulteriori introducono una lacuna e un assioma estraneo. Il controllo del sorgente e quello delle dipendenze assiomatiche devono entrambi respingerle.
5. I risultati includono SHA-256 dei sorgenti Lean, manifest, configurazione e verificatori. Il comando normale esegue tutte le verifiche e confronta il record ricalcolato con quello versionato. Il comando `python3 formal/verification/check.py --record` sostituisce il record dopo una modifica intenzionale e dopo il superamento delle stesse verifiche.

Il nucleo fidato comprende il kernel Lean, il suo runtime, la piattaforma e i principi logici elencati per ogni teorema. Il replay controlla le dipendenze delle prove accettate. La corrispondenza fra enunciato e problema matematico, la scelta del modello e le premesse quantificate richiedono anche la revisione umana o avversariale. Le condizioni matematiche esplicite di un teorema come `complete_criterion` restano presenti nel tipo, anche quando la sua lista di assiomi è vuota.
