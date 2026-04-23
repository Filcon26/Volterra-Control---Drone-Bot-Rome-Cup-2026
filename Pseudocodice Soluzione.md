INIZIALIZZAZIONE

Caricare configurazioni (porta seriale, modello ML, parametri)
Stabilire connessione con Arduino
Se la connessione fallisce → terminare il programma

Caricare modello di Machine Learning (YOLO)
Se il caricamento fallisce → terminare il programma

Individuare la regione della finestra dell’emulatore
Se non trovata → terminare il programma

Inizializzare il tracker ArUco

--------------------------------------------------

LOOP PRINCIPALE

Mentre il sistema è attivo:

    Acquisire frame dalla finestra dell’emulatore
    Convertire il frame in formato utilizzabile

    Se abilitato:
        Ritagliare l’area di interesse

    --------------------------------------------------
    RILEVAMENTO ROVER (ARUCO)

    Cercare marker ArUco nel frame

    Se marker trovato:
        Calcolare posizione normalizzata (x, y)
        Calcolare orientamento (angolo)
    Altrimenti:
        Impostare marker come non rilevato

    --------------------------------------------------
    RILEVAMENTO TARGET (FUOCO)

    Eseguire inferenza con modello ML sul frame

    Se viene rilevato il fuoco:
        Selezionare bounding box con confidenza maggiore
        Calcolare centro del target
    Altrimenti:
        Segnalare target non rilevato

    --------------------------------------------------
    CONTROLLO ROVER

    Se marker rilevato:
        Convertire angolo in gradi
        Inviare angolo ad Arduino tramite seriale
    Altrimenti:
        Non inviare comandi

    --------------------------------------------------
    VISUALIZZAZIONE E DEBUG

    Disegnare:
        bounding box fuoco
        marker ArUco
        centro target

    Mostrare frame elaborato

    Se input utente = uscita:
        interrompere loop

--------------------------------------------------

CHIUSURA

Chiudere connessione seriale
Chiudere finestre grafiche
Terminare programma
