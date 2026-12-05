# Terre Perdute

Gioco da tavolo fantasy da browser, 1-4 giocatori. Ognuno gioca dal proprio browser.

## Avvio
    docker compose up --build
Poi apri http://localhost:8080

## Giocare in più persone, ognuno dal suo browser
1. Chi ospita la partita avvia il container su un PC/server raggiungibile dagli altri.
2. **Stessa rete (casa/ufficio):** gli altri aprono `http://IP-DEL-PC:8080` (es. 192.168.1.20).
3. **Da internet:** usa un tunnel (es. `cloudflared tunnel --url http://localhost:8080`) o un reverse proxy con HTTPS.
   Se usi un proxy, disattiva il buffering su `/api/events`.
4. Il primo giocatore preme **Crea partita**, poi **🔗 Copia il link d'invito** e lo manda agli altri
   (oppure comunica il codice di 4 lettere). Gli altri aprono il link, inseriscono il nome e premono **Unisciti**.
5. L'host preme **Avvia partita**.

Se chiudi la scheda o perdi la connessione: riapri il link e rientra con lo **stesso nome**.
Ogni scheda del browser è un giocatore diverso (utile per provare da soli con più schede).
Le stanze sono in memoria: riavviando il container le partite in corso si perdono.


## Multiplayer: entrare in una partita in corso
- Chi arriva dopo con lo stesso codice stanza (maiuscole/minuscole e spazi non contano) entra come nuovo giocatore (max 4), sceglie la nazione libera e sbarca al proprio turno.
- Se usi lo stesso nome di un giocatore già presente, riprendi il suo posto (se non è connesso).
- Se il browser blocca gli eventi in tempo reale, il gioco si sincronizza ogni ~3,5 s.
- Un avviso (toast) e un banner sulla mappa dicono di chi è il turno.
- Per giocare da altri computer apri l'indirizzo della macchina che ospita Docker, non `localhost`.

## Novità
- **Azioni:** 3 per ogni esercito (con 2 eserciti, 6 azioni a turno; fortezze e certe carte ne aggiungono). Creare il secondo esercito costa 1 azione ma ne dà 2 subito.
- **Carte speciali:** 12 nuove (6 comuni, 6 rare) con effetti: rendita, azione extra, bonus contro i mostri, abbattimento difese.
- **Pannello battaglia:** ogni scontro (assalto, duello, mostro) apre un pannello con gli eserciti, il tiro dei dadi round per round e l'esito. Tutti i giocatori online vedono gli scontri tra giocatori.
- **Schermata iniziale e fazioni:** nuova grafica, tessere fazione con eroe, bonus, abilità e truppe iniziali.
- **Edifici sulla mappa:** torre, città, castello e fortezza ridisegnati.

## Regole aggiornate
- **Azioni:** esplorare e razziare costano 1 azione, conquistare 2. Ogni esercito ha le sue 3 azioni a turno (con 2 eserciti sono 3+3, non utilizzabili da un solo eroe). La Fortezza dà +1 azione a ogni esercito.
- **Truppe:** senza costruzioni si creano solo fanteria leggera, arcieri e cavalleria leggera (la milizia richiede una Città, che si ha dall'inizio). Torre → balestrieri, Castello → picchieri, Fortezza → cavalleria pesante. Karak-Thûl (Maestri d'armi) sblocca i picchieri con la Torre e i balestrieri con la Città.
- **Carte speciali:** si comprano solo le 7 di base (scudo, spada, cotta, stendardo, ascia, armatura, libro). Le altre e le rare si trovano razziando e conquistando, oppure si rubano (60% di probabilità) a un giocatore sconfitto.
- **Pannello battaglia:** mostra le truppe, ogni singolo bonus, i dadi con la formula del totale e il bottino.

## Bilanciamento (test su migliaia di partite simulate)
Un bot che usa le regole reali ha giocato partite a 40 e a 25 punti con una fazione per giocatore, ruotando fazioni e posti.
- **Difficoltà:** mostri più forti, sconfitte che costano risorse, milizia locale e "terra natale" in difesa. **Trono del Vulcano:** 8 turni.
- **Aurelia:** +1 attacco a fanteria e cavalleria, rendita +2🌾 +1🪵 +1⚙️. **Karak-Thûl:** Maestri d'armi, edifici −1🪵, Forgia Runica 3⚙️ + 1🪙. **Silvania:** arcieri +1, balestrieri +1.
Risultato con le regole attuali: vittorie tra il 20% e il 30% per fazione.
Per ripetere il test: `python3 -I tools/sim.py /percorso/index.html 1200 out.json 40`, poi `python3 tools/ana.py out.json`.

## Novità (ultima revisione)
- **Schede fazione**: barre Attacco/Difesa/Economia/Esplorazione con valore numerico, testi e bonus più grandi.
- **Costruzioni**: l'animazione di comparsa parte solo quando l'edificio è nuovo (niente più rimbalzo al click).
- **Turno in corso**: il giocatore attivo ha una cornice luminosa nella lista, il banner in alto brilla del suo colore e l'esagono dell'esercito attivo pulsa.
- **Mostri**: incontri e razzie +1 di difficoltà. Dal turno 4 compaiono fino a 2 **mostri erranti** (☠ = forza, circa 23-27): vagano sulle terre libere; sconfiggerne uno dà una carta rara e 3🪙 2🪵 2🌾 2⛏️, perdere costa perdite doppie.
- **Truppe**: i balestrieri richiedono sempre la Torre. I nani di Karak-Thûl sbloccano i picchieri già con la Torre (invece del Castello). Karak-Thûl *parte* comunque con picchieri e balestrieri.
- **Mappa**: continente più grande (circa 50-54 esagoni, prima 37) generato per crescita casuale, con costa irregolare e approdi calcolati sulla costa.
- Test bot (900-1200 partite per modalità, 40/25 punti): Aurelia 19,7/25,7%, Karak-Thûl 21,0/19,3%, Silvania 27,3/24,7%, Orda 32,0/30,3%.

## Audio
Tutto sintetizzato con Web Audio (nessun file). Tre brani che si fondono tra loro: **menu** (corale, corni e tamburi, epico), **mappa** (liuto e flauto generativi con archi e campane), **battaglia** (D minore, 143 bpm: taiko, galoppo di bassi, archi staccati, ottoni; l'intensità sale a ogni round). Alla fine dello scontro la musica si ferma e parte il jingle di vittoria o sconfitta.
Effetti: click, dadi, spade, colpi, passi, sbarco, esplorazione, costruzione, bottino, carte, monete, ruggito, gong del mostro errante, fanfare, campana di turno, vittoria finale. Due controlli separati in basso a sinistra: 🎵 musica e 🔔 effetti, ciascuno con il suo volume.

## Vista della mappa
Il riquadro si adatta da solo al continente (anche alla fase di approdo, con i margini per le barche). Mare a tutto schermo. Rotellina o pulsanti ＋/－ per lo zoom, trascinamento per spostarsi, ⤢ (o tasto 0) per ricentrare, 🂠 per nascondere la barra delle carte e dare più spazio alla mappa.

## Revisione 3
- **Musica scontri**: all'inizio dello scontro la musica della mappa, il suo drone e la coda di riverbero vengono tagliati subito (silenzio in ~0,3 s), poi parte solo il brano di battaglia.
- **Carte speciali**: dopo una conquista riuscita 75% di ottenerne una (30% rara); battendo un mostro forte 50% (30% rara); nei bottini normali la quota di speciali sale.
- **Assalto**: se il territorio ha una costruzione si combatte al meglio di 5 round (ne servono 3), altrimenti 3. La costruzione **non viene più abbassata**: passa al vincitore insieme a territorio e presidio. Duello = solo l'esercito (3 round), nessun cambio di territorio.
- **Tooltip** al passaggio del mouse su Mercato e Costruzioni: statistiche (con bonus fazione), contro-bonus, costo con risorse possedute (verde/rosso), requisito di costruzione sbloccato/bloccato.
- Test bot (1200 partite/modalità): Aurelia 22,1/24,7%, Karak-Thûl 21,2/21,3%, Silvania 29,2/26,8%, Orda 27,5/27,2% (40/25 punti).

- **Esito per chi guarda**: in uno scontro tra giocatori chi perde vede SCONFITTA (rosso) e chi vince VITTORIA; vale per pannello battaglia, cronaca laterale e suono.

## Sicurezza e deploy
Vedi **SECURITY.md** (analisi e rischi residui). Il codice stanza ora ha **6 caratteri**. Variabili d'ambiente del server: `PORT`, `TRUST_PROXY=1` (dietro Traefik), `ALLOWED_ORIGINS`, `MAX_ROOMS`, `MAX_ROOMS_PER_IP`, `MAX_SSE_PER_IP`, `MAX_STATE_BYTES`. `docker-compose.yml` è quello originale (porta 8080).

## Indigeni (fazione neutrale)

Al centro del continente, lontano dagli approdi (almeno 3 esagoni dalla costa quando possibile), vive una tribù indigena: un villaggio fortificato più 1–2 avamposti vicini. È giocata dal gioco stesso come un bot **puramente difensivo**: non attacca, non si espande, non muove eserciti.

- **Forza proporzionale**: appena un esercito arriva su o accanto a un territorio indigeno, la loro forza si calibra al 90% della forza d'attacco di quel giocatore (minimo 4), più palizzata (+2 villaggio) o terreno familiare (+1 avamposto). Poi resta fissa: chi arriva dopo la trova già definita ("calibrata su <nome>").
- **Come si affrontano**: muovi l'esercito sull'esagono (1 azione, nessun incontro), poi *Assalto agli Indigeni* (2 azioni). Villaggio al meglio di 5 round (ne servono 3), avamposti al meglio di 3. Razzia e Conquista non valgono su territorio indigeno.
- **Premi**: territorio, risorse, carte (villaggio: bottino + carta speciale, spesso rara) e il villaggio diventa una Torre del vincitore. Se perdi, una carta equipaggiata viene ferita (raramente persa).
- Nessuna modifica al server: `G.nv` viaggia nello stato come il resto.
- Bilanciamento (720 partite bot): Aurelia 22%, Karak 23%, Silvania 30%, Orda 25%.
