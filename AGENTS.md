# Istruzioni per il prossimo ciclo

1. Leggere RESEARCH_STATUS.md, ROADMAP.md, il record in protocols/claims.json e le relative versioni in Git prima di proporre una direzione.
2. Specificare macchina, rappresentazione in bit, operazione decisionale o di compilazione, regime di uniformità, quantificatori e falsificatore. Dichiarare le premesse necessarie per applicare ogni lemma.
3. Assegnare due percorsi tra loro indipendenti. Per revisione cieca passare solo enunciati e definizioni, sigillare la prima ricostruzione con SHA-256, quindi aprire i file degli autori. Registrare riuso di contesto e cambio di ruolo.
4. Per ogni claim aggiungere un record strutturato, i corrispondenti nodi e archi tipati, prove, test e obblighi. Un tentativo invalidato conserva ID e controesempio. Un nuovo tentativo deve precisare quale quantificatore o ipotesi è cambiato.
5. Compilare i termini Lean a dipendenze fissate; filtrare gli assiomi e ripetere il controllo del kernel dai sorgenti e dalle dichiarazioni tracciate. Non introdurre placeholder oppure assiomi di dominio per promuovere un enunciato.
6. Eseguire controlli negativi, confronto delle evidenze e review del significato dei teoremi. Registrare un fallimento come tale. Distinguere un test finito, una prova su carta, un lemma kernel e un enunciato ancora ipotetico.
7. Eseguire l'intero replay da un checkout pulito. Rigenerare il manifesto solo dopo aver revisionato i cambiamenti. La rigenerazione del manifesto non sostituisce la revisione delle modifiche. Per il problema del Millennio servono i prerequisiti di protocols/README.md.
