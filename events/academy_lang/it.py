"""Miel Academy in italiano. Stessa struttura e stesso ordine di events/academy_content.py (risposte del quiz nello stesso ordine)."""
# flake8: noqa
M = {
    "decouvrir": {
        "title": "Scoprire Miel e il suo assistente",
        "text": [
            "Miel è un sito interattivo che guida l'organizzatore in ogni fase del suo evento: matrimonio, compleanno, battesimo, cena o evento aziendale.",
            "Tutto inizia con «✨ Nuovo evento». L'assistente pone poi le domande una alla volta: tipo, nome, data, luoghi, lingue, servizi. Il pulsante Pausa conserva il punto esatto, il pulsante Menu permette di tornare a qualsiasi parte.",
            "I servizi si scelgono per evento: biglietto d'invito e RSVP, lista regali, disposizione dei tavoli, Alerter, muro degli auguri, momenti speciali e sito del matrimonio. Si possono aggiungere o togliere in qualsiasi momento.",
            "Il pannello di controllo riunisce tutto: risposte, persone confermate, arrivi il giorno X, budget, link da condividere. Per un professionista è la schermata da mostrare al cliente durante gli incontri.",
        ],
        "exercise": "Crea un evento di prova (per esempio «Matrimonio demo»), avanza con l'assistente fino ai servizi, metti in pausa, poi riprendi dal menu.",
        "quiz": [
            {"q": "Come guida l'assistente la creazione di un evento?", "a": ["Con un unico lungo modulo", "Con domande una alla volta, che si possono mettere in pausa", "Bisogna compilare tutto dall'admin"]},
            {"q": "Cosa fa il pulsante Pausa dell'assistente?", "a": ["Cancella le risposte", "Conserva il punto esatto per riprendere più tardi", "Invia l'invito"]},
            {"q": "I servizi di un evento…", "a": ["si scelgono una volta per tutte", "si scelgono per evento e si modificano in qualsiasi momento", "sono gli stessi per tutti gli eventi"]},
            {"q": "Dove vedere a colpo d'occhio risposte, budget e arrivi?", "a": ["Nel pannello di controllo", "Solo nelle e-mail", "Sul maxischermo"]},
            {"q": "Miel serve a organizzare…", "a": ["solo matrimoni", "matrimoni, compleanni, battesimi, cene ed eventi aziendali", "solo eventi aziendali"]},
        ],
    },
    "invitations": {
        "title": "Inviti, RSVP e accessibilità",
        "text": [
            "Il biglietto d'invito esiste in diversi modelli (Botanico, Moderno, Rosa romantico, Minimal scandinavo, Lusso dorato). La foto si inquadra con un punto di messa a fuoco e uno zoom, per una resa nitida sul telefono come in PDF.",
            "Ogni invitato riceve un link. Risponde (RSVP) nella sua lingua: Miel propone sette lingue, tra cui lingala, swahili, cinese e giapponese. Accompagnatori e bambini sono contati a parte.",
            "L'organizzatore sceglie quali esigenze chiedere: udito (e lingua dei segni), mobilità, vista, alimentazione, altro. Queste informazioni servono poi per la disposizione dei tavoli e per il giorno X.",
            "Consiglio da professionista: verifica con il cliente la lingua principale di ogni famiglia prima dell'invio, e prova il link tu stesso su un telefono.",
        ],
        "exercise": "Nel tuo evento demo, scegli un modello di biglietto, inquadra la foto, aggiungi una seconda lingua, poi rispondi tu stesso all'RSVP da un telefono.",
        "quiz": [
            {"q": "Quante lingue propone Miel agli invitati?", "a": ["2", "7", "12"]},
            {"q": "Chi sceglie le esigenze di accessibilità chieste nell'RSVP?", "a": ["L'organizzatore", "Ogni invitato a caso", "Nessuno, vengono sempre chieste tutte"]},
            {"q": "A cosa servono le esigenze indicate dagli invitati?", "a": ["A niente, vengono solo salvate", "Alla disposizione dei tavoli e all'organizzazione del giorno X", "A calcolare il prezzo"]},
            {"q": "Come adattare la foto del biglietto?", "a": ["Con un punto di messa a fuoco e uno zoom", "Bisogna ritoccarla altrove", "Non si può"]},
            {"q": "Prima di inviare gli inviti di un cliente, un professionista deve…", "a": ["inviare senza provare", "provare il link su un telefono e verificare le lingue", "stampare tutti i biglietti"]},
        ],
    },
    "tables": {
        "title": "Invitati e disposizione dei tavoli",
        "text": [
            "Le categorie (famiglia, amici, colleghi…) aiutano a raggruppare gli invitati. I tavoli d'onore si gestiscono a parte.",
            "La disposizione automatica propone un piano che tiene conto delle categorie, delle lingue di conversazione, dei bambini (con i genitori sotto un'età scelta, o al tavolo dei bambini) e delle esigenze (mobilità vicino all'ingresso, udito vicino al palco).",
            "Poi si può spostare ogni persona a mano. Il piano si esporta in PDF A4 o in un grande poster SVG per la tipografia.",
            "Consiglio da professionista: fai approvare il piano dal cliente due settimane prima, poi bloccalo; le ultime risposte si sistemano a mano.",
        ],
        "exercise": "Aggiungi tre categorie e una decina di invitati di prova, avvia la disposizione automatica, poi sposta due persone a mano.",
        "quiz": [
            {"q": "La disposizione automatica tiene conto…", "a": ["solo dell'ordine di arrivo delle risposte", "delle categorie, delle lingue, dei bambini e delle esigenze", "del nome degli invitati"]},
            {"q": "Dopo la disposizione automatica, si può spostare una persona?", "a": ["Sì, a mano", "No, bisogna ricominciare da capo", "Solo dall'admin"]},
            {"q": "Dove sistemare in priorità un invitato con mobilità ridotta?", "a": ["In fondo alla sala", "Vicino all'ingresso e ai passaggi", "Non importa"]},
            {"q": "Quali formati di stampa del piano esistono?", "a": ["PDF A4 e grande poster SVG", "Solo uno screenshot", "Word"]},
            {"q": "Quando far approvare il piano dal cliente?", "a": ["Il giorno stesso", "Circa due settimane prima, poi bloccarlo", "Mai"]},
        ],
    },
    "alerter": {
        "title": "Alerter: attività, promemoria, budget e delegati",
        "text": [
            "Alerter è la lista delle cose da fare. Ogni attività ha una data e un'ora modificabili; finché non le cambi, Miel le ricalcola automaticamente a partire dalla data dell'evento («↺ torna all'automatico»).",
            "Per ogni attività si scelgono i momenti dei promemoria: 1 settimana, 3 giorni, 1 giorno, 3 h, 1 h prima, oppure all'ora stabilita. I promemoria arrivano per e-mail, in Miel (campanella e assistente) e su Telegram se l'account è collegato.",
            "I ruoli permettono di delegare: testimone, catering, DJ… Ogni delegato riceve i propri promemoria.",
            "Il budget segue le spese per voce; Miel avvisa all'80 % e oltre il 100 %.",
        ],
        "exercise": "Crea un'attività «Confermare il catering», cambiane la data, scegli due momenti di promemoria, poi delegala a un ruolo «Catering».",
        "quiz": [
            {"q": "Cosa succede a un'attività di cui non si è cambiata la data?", "a": ["Resta fissa", "Miel la ricalcola a partire dalla data dell'evento", "Viene cancellata"]},
            {"q": "Da dove arrivano i promemoria?", "a": ["E-mail, Miel (campanella e assistente) e Telegram se collegato", "Solo per posta", "Solo per SMS"]},
            {"q": "A cosa serve il pulsante «↺ torna all'automatico»?", "a": ["A cancellare l'attività", "A lasciare di nuovo a Miel il calcolo della data", "A cambiare lingua"]},
            {"q": "A cosa servono i ruoli?", "a": ["A delegare attività con i propri promemoria", "A cambiare i colori", "A bloccare gli invitati"]},
            {"q": "Quando avvisa Miel per il budget?", "a": ["Mai", "All'80 % e oltre il 100 %", "Solo al 10 %"]},
        ],
    },
    "jour-j": {
        "title": "Il giorno X: muro, momenti speciali, maxischermo, diretta",
        "text": [
            "Il muro degli auguri riceve i messaggi degli invitati; foto e video partono direttamente verso il gruppo Telegram dell'evento.",
            "I momenti speciali (rivelazione con conto alla rovescia e foto, messaggio a sorpresa, conto alla rovescia verso un'ora) compaiono contemporaneamente sui telefoni e sul maxischermo.",
            "Il maxischermo mostra gli auguri in diretta, con sottotitoli, musica in grafica e il pulsante «🎶 Avvia la musica» per riprodurre la canzone scelta.",
            "La diretta video (YouTube, Vimeo o Facebook) permette agli invitati assenti di seguire la cerimonia dal sito e dal muro; anche il maxischermo può mostrarla.",
            "Consiglio da professionista: prova il maxischermo e l'audio nella sala il giorno prima, con il cavo vero e la connessione vera.",
        ],
        "exercise": "Apri il maxischermo del tuo evento demo, pubblica un augurio dal telefono, prepara un momento «messaggio a sorpresa» e avvialo.",
        "quiz": [
            {"q": "Dove vanno le foto e i video inviati dagli invitati?", "a": ["Nel gruppo Telegram dell'evento", "Vanno persi", "In un'e-mail a ogni invitato"]},
            {"q": "Dove compaiono i momenti speciali?", "a": ["Solo nell'admin", "Contemporaneamente sui telefoni e sul maxischermo", "Solo su carta"]},
            {"q": "Perché bisogna premere «🎶 Avvia la musica»?", "a": ["I browser chiedono un gesto prima di riprodurre audio", "Per pagare la musica", "Per registrarla"]},
            {"q": "Quali link di diretta video accetta Miel?", "a": ["Qualsiasi sito", "YouTube, Vimeo o Facebook", "Solo file MP4"]},
            {"q": "Quando provare il maxischermo?", "a": ["Mai, funziona sempre", "Il giorno prima, nella sala, con l'attrezzatura vera", "Dopo l'evento"]},
        ],
    },
    "pro": {
        "title": "Lavorare da professionista con Miel",
        "text": [
            "Miel Pro riunisce tutti i tuoi eventi in un pannello. La quota conta gli eventi attivi contemporaneamente (Pro 5 o Pro 12): un evento passato libera il suo posto.",
            "Il tuo logo compare sugli inviti e sul sito dei tuoi clienti. Il link «accesso cliente» permette al cliente di seguire il suo evento (risposte, persone confermate, attività) senza account e senza poter rompere nulla.",
            "Per i privati, Miel inizia con una prova gratuita di 5 giorni per 5 persone; i pacchetti si pagano una sola volta per evento, senza abbonamento. Gli invitati non pagano mai.",
            "Il certificato «Partner Miel certificato» è valido 2 anni. È una certificazione dello strumento Miel, non un diploma ufficiale: presentalo così ai tuoi clienti.",
        ],
        "exercise": "Apri il tuo spazio Pro, aggiungi il logo, collega il tuo evento demo e crea il suo link di accesso cliente; apri quel link in una finestra privata.",
        "quiz": [
            {"q": "Cosa conta la quota Miel Pro?", "a": ["Il numero totale di eventi da sempre", "Gli eventi attivi contemporaneamente", "Il numero di invitati"]},
            {"q": "Cosa permette il link di accesso cliente?", "a": ["Seguire l'evento senza account, in sola lettura", "Cancellare l'evento", "Cambiare pacchetto"]},
            {"q": "Gli invitati pagano qualcosa?", "a": ["Sì, 1 € ciascuno", "Mai", "Solo per l'RSVP"]},
            {"q": "Come presentare il certificato Miel a un cliente?", "a": ["Come un diploma statale", "Come una certificazione dello strumento Miel, valida 2 anni", "Come una licenza da agenzia di viaggi"]},
            {"q": "Quanto dura la prova gratuita per un privato?", "a": ["5 giorni, per 5 persone", "1 anno", "Non c'è prova"]},
        ],
    },
}
