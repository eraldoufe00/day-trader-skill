# Diario della prova simulata: cosa impariamo

Come funziona:
- Dopo ogni operazione aggiungo qui una riga: cosa è successo e cosa si nota.
- I numeri di ogni operazione sono in `dettagli.jsonl`. Per ognuna c'è anche il punto più alto e
  quello più basso toccati, e quanta strada ha fatto verso il target (`verso_target_pct`)
  e verso lo stop (`verso_stop_pct`).
- Ogni 10 operazioni, oppure quando l'utente lo chiede, rileggo tutto e propongo eventuali
  modifiche alla regola, con i numeri a sostegno. La regola cambia solo con il suo ok,
  e ogni cambio apre una nuova fase qui sotto, così i risultati restano confrontabili.
- Una o due operazioni non bastano per concludere nulla: servono decine di casi.

## Regole cambiate finora
- 2026-12-04: il guadagno possibile al target, commissioni comprese, deve essere almeno pari
  alla perdita possibile allo stop. Motivo: con 100 € la regola aveva scelto Uber, che avrebbe
  perso soldi anche arrivando al target.
- 2026-12-04: capitale da 100 € a 500 € finti, perdita massima 10 € a operazione (2 %).
  Motivo: con 100 € le commissioni (2 € a giro, cioè il 2 %) rendevano impossibile guadagnare.

## Fase "prova-100" (100 €, chiusa il 2026-12-04)
- 2026-12-03 IONQ: chiusa a fine giornata, −0,50 €. Il prezzo è salito un po' (+1,50 €),
  ma le commissioni (2 €) se lo sono mangiato. Ha fatto solo il 20 % della strada verso il target.
- 2026-12-04: nessuna operazione, perché con 100 € nessuna azione poteva coprire le commissioni.

## Fase "prova-500" (500 € finti, dal 2026-12-04)
- 2026-12-04 ZTS: chiusa a fine giornata, −5,10 €. È scesa fino all'85 % della strada verso lo stop,
  ma è salita solo fino al 33 % di quella verso il target.
- 2026-12-07 SPCX (SpaceX): stop toccato, −7,08 €. Prima è salita fino al 35 % della strada verso il target,
  poi è scesa fino allo stop. Prima operazione chiusa allo stop.

## Cose da tenere d'occhio (ipotesi, non ancora conclusioni)
- Su 3 operazioni (IONQ, ZTS, SPCX) nessuna ha raggiunto il target: il massimo è stato il 20 %, il 33 % e il 35 %
  della strada. Due sono finite a fine giornata, una allo stop. Se continua così, il target a 2 volte
  il rischio potrebbe essere troppo lontano per una sola giornata. Da rivalutare alla 10ª operazione.
- Il filtro sulle notizie scarta anche articoli innocui: per esempio ha segnato come "legale" un articolo
  sui dividendi di Coca-Cola, e il 7/12 ha scartato NVDA e ANT per articoli su previsioni di mercato.
  Contare quanti titoli scarta così e se ne vale la pena.
