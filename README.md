# Volterra-Control: DroneBot - Rome Cup 2026
Repository ufficiale del team Volterra Control per la partecipazione alla Rome Cup 2026 categoria Drone Bot

**Descrizione del progetto**

Il progetto consiste nello sviluppo di un sistema autonomo cooperativo composto da un drone e un rover terrestre, progettato per operare in uno scenario simulato di emergenza.
L’obiettivo è l’identificazione automatica di un’area target, rappresentata da un’immagine di fuoco, e la guida di un veicolo terrestre all’interno di tale area utilizzando esclusivamente informazioni visive acquisite dal drone. L’intero processo avviene senza intervento diretto sull’unità terrestre, in conformità con i vincoli della competizione.
Il sistema è stato progettato evitando approcci deterministici basati su sequenze predefinite, privilegiando invece una gestione dinamica e adattiva del comportamento basata sui dati acquisiti in tempo reale.



**Architettura del sistema**

L’architettura si basa su due componenti principali: un modulo aereo, rappresentato dal drone DJI NEO, e un modulo terrestre, costituito da un rover radiocomandato modificato.
Il drone svolge il ruolo di nodo centrale del sistema, occupandosi dell’acquisizione del flusso video e dell’elaborazione delle informazioni visive. Il rover, opportunamente adattato, riceve comandi generati da un sistema di controllo che si basa esclusivamente sui dati elaborati dal drone.
L’interazione tra i due moduli non avviene tramite una comunicazione diretta tra sensori condivisi, ma attraverso un processo decisionale centralizzato basato sulla visione, che consente al drone di coordinare il movimento del rover.



**Visione artificiale e riconoscimento del target**

Il sistema implementa una pipeline di visione artificiale progettata per operare in tempo reale. Il riconoscimento dell’immagine del fuoco è affidato a un modello di Machine Learning sviluppato dal team, addestrato su un insieme di dati selezionati per garantire robustezza rispetto a variazioni ambientali quali illuminazione, prospettiva e rumore visivo.
Il processo di riconoscimento consente di identificare la posizione del target all’interno del campo visivo del drone, fornendo le informazioni necessarie per le fasi successive di localizzazione e guida.


**Localizzazione e tracking del rover**

La localizzazione del rover è realizzata mediante l’utilizzo di un marker ArUco posizionato sulla parte superiore del veicolo. La telecamera del drone, orientata verso il basso, consente di rilevare il marker e stimarne in tempo reale posizione e orientamento relativi.
A partire da queste informazioni, il sistema è in grado di calcolare lo scostamento tra la posizione attuale del rover e l’area target. Questo processo di tracking continuo rappresenta un elemento fondamentale per la stabilità e la precisione del sistema di guida.



**Sistema di guida autonoma**

Il controllo del rover è affidato a un sistema di guida semi-autonomo in cui le decisioni vengono prese sulla base dei dati visivi elaborati dal drone. Il pilota interviene esclusivamente nel controllo del drone, mentre il movimento del rover è completamente autonomo.
L’algoritmo di controllo non si basa su sequenze di azioni predefinite, ma su una logica dinamica che consente di adattare il comportamento del sistema in funzione del contesto. Questo approccio garantisce maggiore flessibilità e aderenza allo spirito della competizione, che richiede soluzioni non deterministiche.



**Pipeline operativa**

Il funzionamento del sistema può essere descritto come una sequenza continua di operazioni che partono dall’acquisizione del flusso video da parte del drone e proseguono con il riconoscimento dell’immagine del fuoco tramite il modello di Machine Learning. Successivamente viene individuato il rover attraverso il marker ArUco e ne viene effettuato il tracking in tempo reale.
Le informazioni ottenute vengono elaborate per determinare le azioni correttive necessarie alla guida del rover, che viene progressivamente condotto verso l’area target. L’intero processo avviene in tempo reale, garantendo una risposta rapida e coerente alle variazioni dell’ambiente.



**Innovazioni tecnologiche**

Il progetto si distingue per l’integrazione di tecniche di Machine Learning e visione artificiale all’interno di un sistema cooperativo aria-terra. L’utilizzo del drone come centro decisionale rappresenta un elemento chiave, in quanto consente di centralizzare l’elaborazione e il controllo.
Un ulteriore elemento innovativo è rappresentato dall’approccio non deterministico alla guida del rover, che si basa su dati visivi e non su sequenze di movimenti predefinite. Questo consente al sistema di adattarsi dinamicamente alle condizioni operative.
La progettazione del software segue un’architettura modulare, che facilita la manutenzione, il debugging e l’estensione del sistema. Tale struttura rende possibile l’integrazione di ulteriori funzionalità e miglioramenti futuri senza compromettere la stabilità del sistema.



**Struttura del software**

Il software è organizzato secondo una suddivisione in moduli funzionali, ciascuno dedicato a una specifica fase della pipeline, tra cui acquisizione dei dati, elaborazione delle immagini, riconoscimento del target, tracking del rover e controllo del movimento.
Questa organizzazione consente una chiara separazione delle responsabilità e favorisce lo sviluppo collaborativo, oltre a rendere il sistema più robusto e facilmente scalabile.



**Sviluppi futuri**

Il sistema può essere ulteriormente evoluto attraverso l’integrazione di tecniche avanzate di localizzazione e mappatura, il miglioramento del modello di Machine Learning e l’aumento del livello di autonomia decisionale.
Ulteriori sviluppi potrebbero includere l’applicazione del sistema in contesti reali, come operazioni di ricerca e soccorso o interventi in ambienti pericolosi.



**Conclusione**

Il progetto dimostra la possibilità di realizzare un sistema autonomo cooperativo basato su visione artificiale, in grado di prendere decisioni in tempo reale senza ricorrere a logiche deterministiche.
L’integrazione tra drone e rover rappresenta un passo significativo verso lo sviluppo di sistemi intelligenti complessi, con potenziali applicazioni in scenari reali ad alto impatto.

