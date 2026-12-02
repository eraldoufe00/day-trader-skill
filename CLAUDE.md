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
