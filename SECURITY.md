# Terre Perdute — analisi di sicurezza

Architettura: un solo processo Node (solo moduli built-in, **zero dipendenze npm**) che serve `index.html` e le stanze multiplayer (SSE + POST). Stato delle partite **solo in memoria**. Nessun account, nessun database, nessun cookie.

## Problemi trovati e come sono stati risolti

| # | Gravità | Problema (versione precedente) | Soluzione |
|---|---|---|---|
| 1 | **Critica** | **Crash remoto senza autenticazione**: una richiesta `POST /api/join` con body `null` (o `state:{G:{}}` con token valido) generava un'eccezione non gestita e **terminava il processo** (verificato). | Ogni handler è in try/catch, il body deve essere un oggetto JSON, tipi validati; `uncaughtException`/`unhandledRejection` loggati senza uscire. |
| 2 | **Alta** | **XSS tra giocatori**: lo stato di gioco lo invia il client del giocatore di turno e gli altri lo mostrano con `innerHTML`. Un partecipante malevolo poteva inserire HTML/JS in log, nomi, carte e farlo eseguire sui browser degli altri (furto del token = impersonificazione). | Il server ripulisce ricorsivamente tutte le stringhe e le chiavi dello stato (`< > & " ' \` \\`, caratteri di controllo, `__proto__`…); i nomi e le fazioni dei giocatori li decide il server; il client ripulisce di nuovo ciò che riceve (difesa in profondità); **CSP** con `connect-src 'self'` e `img-src 'self' data:` impedisce l'esfiltrazione verso domini esterni. Verificato che nessuna stringa legittima del gioco contiene quei caratteri (328 stati di partite simulate). |
| 3 | **Alta** | Codici stanza di 4 caratteri (65.536 possibilità): chiunque poteva enumerarli, entrare nelle stanze altrui (anche a partita in corso) o rientrare al posto di un giocatore offline conoscendone il nome. | Codici da **6 caratteri su alfabeto di 32** (≈1 miliardo, generati con `crypto.randomInt`); i tentativi su codici inesistenti sono limitati (40 ogni 10 min per IP). Verificato: il brute-force viene bloccato dopo ~37 tentativi. |
| 4 | **Alta** | Nessun limite di risorse: body fino a 3 MB per richiesta, stanze e connessioni SSE illimitate, richieste lente (slowloris). | Body max 8 KB (400 KB per lo stato), timeout 10 s sul body, 30 s su header/richiesta; max 200 stanze, 4 per IP; max 12 connessioni SSE per stanza e 10 per IP; rate limit per IP (600 richieste/min, 6 create e 60 join ogni 10 min); client SSE lenti disconnessi; pulizia stanze inattive (lobby 2 h, partite 24 h). |
| 5 | Media | **Token nell'URL** (`?token=`): finisce nei log di Traefik/proxy e nella cronologia. | Il token viaggia nell'header `X-Token` (il client usa `fetch` in streaming al posto di `EventSource`); nell'URL non è più accettato. |
| 6 | Media | **CSRF/abuso cross-site**: qualunque sito poteva inviare POST al server (es. creare stanze). | Solo `Content-Type: application/json` (forza il preflight CORS, che il server non concede) e controllo `Origin` (uguale a `Host`, oppure `ALLOWED_ORIGINS`). |
| 7 | Media | Stato non validato: il giocatore di turno poteva far tornare indietro il turno, passare il turno a chiunque, inviare strutture enormi/annidate o più di 4 giocatori. | Il server verifica forma dello stato, ≤4 giocatori, turno non decrescente, cambio turno solo al giocatore successivo, profondità/dimensione massime. |
| 8 | Bassa | Assenza di header di sicurezza. | CSP, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy: no-referrer`, COOP/CORP, Permissions-Policy, HSTS (quando dietro HTTPS). |
| 9 | Bassa | Confronto dei token non a tempo costante; metodi HTTP non previsti accettati. | `timingSafeEqual`; solo GET/POST/HEAD (gli altri → 405). |
| 10 | Bassa | Container come root, Node 20 (a fine vita), nessun healthcheck. | Dockerfile: utente `node`, `node:22-alpine`, healthcheck. (`docker-compose.yml` è rimasto quello originale.) |

## Rischi residui (da conoscere)

1. **Il gioco è "client-authoritative"**: le regole girano nel browser del giocatore di turno e il server ne accetta lo stato. Un partecipante tecnicamente capace **può barare** (risorse, dadi, punteggio) nella *propria* partita. Non può però danneggiare il server né eseguire codice sui browser degli altri (punti 1-2). Per partite tra amici è accettabile; per partite aperte a sconosciuti servirebbe portare il motore delle regole sul server (lavoro consistente, posso farlo se serve).
2. **Rientro con lo stesso nome**: chi conosce codice stanza *e* nome di un giocatore offline può riprenderne il posto. Il codice da 6 caratteri è il segreto: condividi il link d'invito solo con chi vuoi.
3. **DoS volumetrico** (banda/SYN flood) non è risolvibile dall'applicazione: serve il livello rete (firewall del provider, Cloudflare o simili).
4. Le partite stanno in memoria: un riavvio del container le cancella (i client lo segnalano).

## Quando metterai Traefik davanti (da fare da te)

Il codice è già predisposto, serve solo configurare l'ambiente del container:

- `TRUST_PROXY=1` — **importante**: senza, tutti i giocatori appaiono con l'IP di Traefik e i limiti per IP (richieste, connessioni SSE) si applicano a tutti insieme. Attivalo solo se il container è raggiungibile *unicamente* da Traefik (non pubblicare la porta 8080 sull'host), altrimenti un client potrebbe falsificare `X-Forwarded-For`.
- `ALLOWED_ORIGINS=https://tuo.dominio` — facoltativo: di default il server accetta solo richieste con `Origin` uguale a `Host`, che con Traefik (host preservato) funziona già.
- Non mettere il middleware `compress` sul router del gioco: buffera gli stream SSE.
- Dietro Cloudflare o un altro CDN l'IP del client va configurato in Traefik (`forwardedHeaders.trustedIPs`).

## Come ripetere i test

`python3 tools/attack_test.py` (avvia il server su porta 8097 e lancia ~47 controlli: body malformati, origini estranee, XSS nello stato, brute-force, limiti SSE, slowloris, traversal dei percorsi).
