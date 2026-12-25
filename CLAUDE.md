# Progetto trading (day-trader-skill + filtro Trade Republic)

## Regole fisse
- Solo trading simulato. Non cambiare mai `"paper": true` né `ALPACA_PAPER_TRADE`.
- Gli ordini reali li inserisco io a mano su Trade Republic: tu prepari solo il piano
  (titolo, ingresso, stop, target, numero di azioni) e me lo mostri.
- Rispondimi in italiano.
- Non sono un trader: usa un linguaggio semplice, evita il gergo e spiega in poche parole
  ogni termine tecnico (RSI, stop, target, range d'apertura...).

## Filtro Trade Republic
- Lo scanner deve usare sempre l'elenco filtrato: aggiungi
  `--universe trader/universe-tr.txt` a ogni `scan.py daily` e `scan.py orb`.
- Se `trader/universe-tr.txt` manca o ha più di 7 giorni, prima esegui:
  1. `python3 .claude/skills/trader-scanner/scan.py universe`
  2. `python3 tr_universe.py`
- Quando ti dico "c'è su Trade Republic" aggiungi il ticker a `trader/tr-include.txt`;
  quando ti dico "non c'è" aggiungilo a `trader/tr-exclude.txt`. Poi rilancia `python3 tr_universe.py`.

## Promemoria per i piani
- I livelli della skill sono in dollari sui prezzi USA; su Trade Republic il titolo è in euro:
  indicami anche i livelli convertiti al cambio del momento, avvisandomi che sono approssimativi.
- Considera 1 € di commissione per ordine (2 € tra entrata e uscita).

## Prova simulata (500 € finti, nessun soldo vero; perdita massima 10 € a operazione)
- Dal 23/12/2026 fase "prova-500-v3": stop al minimo del range dei primi 15 minuti, filtro notizie solo sui
  titoli che nominano l'azienda, e filtro mercato (si opera solo se SPY è sopra il massimo dei suoi primi 15 minuti).
  Dal 28/12/2026 niente operazioni nelle mezze giornate di Borsa (chiusura alle 13:00 NY).
  Vedi `trader/sim/lezioni.md`.
- Comportati da trader esperto che migliora il processo di continuo: ogni sera, con il risultato, una riga su cosa
  avrebbe fatto meglio quel giorno; ogni venerdì sera una revisione della settimana con `python3 sim_varianti.py`
  e almeno una proposta concreta con i numeri (e quanti casi la sostengono). Mai applicarla senza il mio ok.
- Dal 4/12/2026. La prima prova con 100 € è archiviata in `trader/sim/*-prova-100.*`:
  con 100 € le commissioni (2 € a operazione) rendevano impossibile ogni guadagno.
- `sim.py` applica ogni giorno la stessa regola fissa (descritta in cima al file) e registra
  tutto in `trader/sim/state.json` e `trader/sim/log.csv`: questi file vanno sempre committati
  e pubblicati su `main`, altrimenti la prova si perde tra una sessione e l'altra.
- Giorni di Borsa, verso le 10:25 a New York: `scan.py orb --universe trader/universe-tr.txt`,
  poi `python3 sim.py open`. Verso le 16:05 a New York: `python3 sim.py close` e `python3 sim.py status`.
- Impara da ogni operazione: dopo ogni `sim.py close` aggiungi una riga a `trader/sim/lezioni.md`
  (cosa è successo, quanto si è avvicinato a target e stop, da `trader/sim/dettagli.jsonl`) e aggiorna
  le ipotesi. Non cambiare mai la regola senza il mio ok, e annota ogni cambio in `lezioni.md`.
- Riferisci all'utente in parole semplici, con importi in euro. È una simulazione: mai dirgli
  di ripetere l'operazione con soldi veri.
