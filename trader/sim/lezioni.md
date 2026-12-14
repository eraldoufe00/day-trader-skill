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
- 2026-12-08 SPCX (SpaceX, di nuovo): target raggiunto, +8,23 €. Prima è scesa fino al 32 % della strada
  verso lo stop, poi è salita oltre il target (fino al 124 % della strada). Prima operazione in guadagno.
- 2026-12-09 MSTR (Strategy, legata al bitcoin): stop toccato, −8,75 €. È salita fino al 31 % della strada
  verso il target, poi è scesa fino allo stop.
- 2026-12-10 SARO (StandardAero): chiusa a fine giornata, −5,01 €. È salita fino al 34 % della strada verso
  il target e scesa fino al 51 % di quella verso lo stop. Mattinata debole: molte azioni dello scan erano già
  tornate sotto lo stop.
- 2026-12-11 SPCX (SpaceX, terza volta): chiusa a fine giornata, +4,63 €. È salita fino al 54 % della strada
  verso il target e ha chiuso vicino al massimo; è scesa solo fino al 28 % di quella verso lo stop.
- 2026-12-14 ALAB (Astera Labs): stop toccato, −7,92 €. È salita solo fino al 12 % della strada verso il target,
  poi è scesa allo stop. Stop molto largo (6,36 $), quindi una sola azione.

## Cose da tenere d'occhio (ipotesi, non ancora conclusioni)
- Su 8 operazioni (IONQ, ZTS, SPCX, SPCX, MSTR, SARO, SPCX, ALAB) il target è stato raggiunto una volta (8/12).
  Nelle altre sette la strada fatta verso il target è stata il 20 %, il 33 %, il 35 %, il 31 %, il 34 %, il 54 % e il 12 %.
  Quattro sono finite a fine giornata (due in guadagno: IONQ prima delle commissioni, SPCX l'11/12), tre allo stop.
- Lo schema "sale poco verso il target e poi torna indietro" si è visto 6 volte su 8. Alla 10ª operazione
  ricalcolare con i dati salvati se un target più vicino (per esempio 1 volta il rischio) o un'uscita
  parziale avrebbe fatto meglio. Ancora pochi casi.
- Con un target a 2 volte il rischio basta vincere poco più di una volta su tre per non perdere
  (commissioni a parte). Finora in guadagno: 2 su 8 (1 al target, 1 a fine giornata).
- SPCX è stata scelta 3 volte su 7 nella fase da 500 € (1 stop, 1 target, 1 fine giornata in guadagno):
  la regola tende a ripescare le azioni più scambiate del momento.
- Il filtro sulle notizie scarta anche articoli innocui: per esempio ha segnato come "legale" un articolo
  sui dividendi di Coca-Cola, il 7/12 ha scartato NVDA e ANT per articoli su previsioni di mercato,
  il 9/12 ha scartato SPCX per un articolo su Synopsys (un'altra azienda) e ANT per uno su Broadcom.
  Il 14/12 ne ha scartate 6 (tra cui DELL e CSCO per previsioni di mercato, AMZN per un articolo su Oracle).
  Sembra che il filtro guardi anche articoli che citano l'azienda solo di passaggio.
  Contare quanti titoli scarta così e se ne vale la pena.
