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
- 2026-12-25 (vale dal 28/12), approvato dall'utente: niente operazioni nelle mezze giornate di Borsa (chiusura
  alle 13:00 NY), prese dal calendario dello scanner. Motivo: poco tempo e pochi scambi (1 caso: NVDA 24/12, −3,74 €).
- 2026-12-22 (vale dal 23/12), approvato dall'utente: filtro mercato. Si opera solo se l'S&P 500 (SPY) è sopra
  il massimo dei suoi primi 15 minuti al momento della scelta; altrimenti nessuna operazione quel giorno.
  Motivo: ricalcolando le 12 operazioni da 500 € (stop largo), solo 3 erano in giorni con il mercato forte:
  +7,03 € con 2 vinte su 3, contro −22,36 € delle altre 9. Solo 3 casi: da verificare.
  Nello stesso ricalcolo non hanno aiutato né l'ingresso subito alla rottura (−13,37 € contro −15,33 €)
  né l'uscita dopo 30 minuti (−13,92 € / −19,14 €). Da ora revisione ogni venerdì (`sim_varianti.py`).
- 2026-12-19 (vale da lunedì 21/12), approvato dall'utente dopo la revisione delle 10 operazioni:
  1. stop al minimo del range dei primi 15 minuti (prima: a metà del range);
  2. target invariato a 2 volte il rischio;
  3. il filtro notizie conta solo i titoli che nominano l'azienda o il ticker (limite noto: un articolo
     che cita l'azienda in un elenco, per esempio "Profiling Dell, NetApp...", la fa ancora scartare);
  4. lo scan di ogni giorno viene salvato in `trader/sim/scan/` per le prossime revisioni.
  Il capitale prosegue da 474,29 €; le operazioni da qui in poi sono la fase "prova-500-v2".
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
- 2026-12-15 ANT (Anthropic): stop toccato, −7,77 €. È scesa quasi subito esattamente al prezzo dello stop
  (127,08 $), facendo solo l'1 % della strada verso il target. Più tardi è risalita e ha chiuso a 129,98 $:
  senza stop la perdita sarebbe stata di circa 2,40 €.
  Correzione: sim.py prima non contava lo stop se il minimo era uguale allo stop al centesimo (i prezzi di
  Yahoo hanno decimali in più, 127.08000183); ora confronta al centesimo, come farebbe un vero ordine stop.
  Controllato: nessuna operazione precedente era in questo caso.
- 2026-12-16 AMGN (Amgen): chiusa a fine giornata, −2,44 €. Giornata piatta: è salita fino al 24 % della strada
  verso il target e scesa fino al 37 % di quella verso lo stop, chiudendo quasi al prezzo d'ingresso.
  Le commissioni (2 €) sono quasi tutta la perdita.
- 2026-12-17 CRWD (CrowdStrike): chiusa a fine giornata, −0,23 €. Ha chiuso un po' sopra l'ingresso (+1,77 €),
  ma le commissioni hanno portato il risultato sotto zero.

## Revisione dopo 10 operazioni (fase prova-500, 17/12/2026)
Risultato reale: 468,56 € su 500, cioè −31,44 € (−6,3 %). In guadagno 2 operazioni su 10.
Le commissioni (2 € × 10 = 20 €) pesano per circa due terzi della perdita.

Ricalcolo con i prezzi veri da 5 minuti di quei giorni: stesso titolo, stessa ora e stesso prezzo d'ingresso,
capitale fisso a 480 € e perdita massima di 10 € per operazione (per questo le azioni comprate possono
differire di poco dal reale).
| stop | target | totale 10 operazioni | in guadagno |
|---|---|---|---|
| metà del range (attuale) | 2 × rischio (attuale) | −32,56 € | 2 |
| metà del range | 1,5 × rischio | −34,50 € | 2 |
| metà del range | 1 × rischio | −36,16 € | 2 |
| minimo del range (più largo) | 2 × rischio | −12,38 € | 2 (2 operazioni saltate) |
| minimo del range | 1,5 × rischio | −11,55 € | 2 (2 saltate) |
| minimo del range | 1 × rischio | −14,24 € | 2 (2 saltate) |

Cosa dicono i numeri:
- Ipotesi "target troppo lontano": SMENTITA. Un target più vicino avrebbe perso di più, perché le uscite in
  guadagno si accorciano mentre le perdite restano uguali.
- Stop più largo (al minimo dei primi 15 minuti): avrebbe perso circa un terzo (−12 € invece di −33 €).
  Due motivi: MSTR e ANT non avrebbero toccato lo stop, e le posizioni sarebbero state più piccole
  (stop più lontano = meno azioni per restare entro 10 €). Su 10 casi resta un'indicazione, non una prova.
- In nessuna versione la regola guadagna: finora non mostra un vantaggio, nemmeno senza commissioni.
- Filtro notizie: non ricalcolabile, perché gli elenchi dello scan non venivano salvati.

Proposte all'utente (in attesa del suo ok, non applicate):
1. Stop al minimo del range dei primi 15 minuti invece che a metà.
2. Target invariato a 2 volte il rischio.
3. Filtro notizie solo sui titoli che nominano davvero l'azienda o il ticker.
4. Salvare ogni giorno l'elenco dello scan, per poter ricalcolare anche il filtro alla prossima revisione.

## Dopo la revisione (regola ancora invariata, in attesa dell'ok dell'utente)
- 2026-12-18 ANT (Anthropic): chiusa a fine giornata, +5,73 €. È arrivata all'87 % della strada verso il target
  ed è scesa solo al 28 % di quella verso lo stop. Una sola azione, perché lo stop era largo (5,18 $).

## Fase "prova-500-v2" (dal 21/12/2026: stop al minimo del range, filtro notizie corretto)
- Prossima revisione alla 10ª operazione di questa fase: confrontare con le 10 della fase precedente.
- 2026-12-21 MSTR (Strategy) [1/10]: stop toccato, −10,02 €. È salita fino al 26 % della strada verso il target,
  poi è scesa sotto il minimo dei primi 15 minuti. Lo stop più largo non è bastato: il prezzo ha rotto anche il minimo.
  Con lo stop largo la perdita al massimo resta di 10 € (meno azioni), ma quando scatta si perde tutto quel massimo.
- Correzione 22/12: lo stop veniva arrotondato un centesimo sotto il minimo per un errore di calcolo con i decimali
  (133,89 → 133,88). Corretto in sim.py e nell'operazione di oggi (NVDA, stop 133,89). Il 21/12 (MSTR) non era coinvolto.
- 2026-12-22 NVDA (Nvidia) [2/2, ultima della v2]: chiusa a fine giornata, −5,67 €. È salita solo al 6 % della strada
  verso il target ed è scesa al 93 % di quella verso lo stop. Il mercato (SPY) alle 10:30 era sotto il massimo dei
  suoi primi 15 minuti: con il filtro mercato (attivo dal 23/12) oggi la regola sarebbe rimasta ferma.

## Fase "prova-500-v3" (dal 23/12/2026: v2 + filtro mercato)
- Revisione ogni venerdì sera.
- 2026-12-23: nessuna operazione, filtro mercato (SPY 729,33 sotto il massimo dei primi 15 minuti, 731,57).
  Senza filtro la regola avrebbe preso 1 azione SPCX a 157,77 $ e chiuso a fine giornata a 156,04 $: circa −3,60 €
  (stima con `sim_senza_filtro.py`). Il filtro ha fatto risparmiare circa 3,60 €.
- 2026-12-24 NVDA (Nvidia) [1ª operazione v3]: giornata corta (chiusura alle 13:00 NY), venduta all'ultima barra
  a 142,00 $, −3,74 €. È salita al 17 % della strada verso il target, scesa al 56 % di quella verso lo stop.
  Il mercato era appena sopra il suo massimo dei primi 15 minuti (+0,1 %): filtro superato di pochissimo.
  Ipotesi da verificare: evitare le mezze giornate (vigilie, poco tempo e pochi scambi) e chiedere al mercato
  un margine minimo sopra il massimo, per esempio +0,2 %.

- 2026-12-28: nessuna operazione, filtro mercato (SPY 737,16 appena sotto il massimo dei primi 15 minuti, 737,34: −0,02 %).
  Senza filtro la regola avrebbe preso 3 NVDA a 139,82 $, chiuse a fine giornata a 141,62 $: circa +3,05 € (stima).
  Il filtro questa volta ha fatto perdere un guadagno. Conto dei giorni fermati: 23/12 −3,60 € evitati, 28/12 +3,05 € persi.
- 2026-12-29: nessuna operazione, filtro mercato (SPY 737,40 sotto 738,67, −0,17 %). Senza filtro: 1 SPCX a 157,27 $,
  chiusa a fine giornata a 154,52 $, circa −4,57 € (stima). Conto dei giorni fermati finora: 3 giorni,
  −3,60 −4,57 evitati e +3,05 persi = circa 5,10 € risparmiati.
- 2026-12-30: nessuna operazione, filtro mercato (SPY 735,21 sotto 736,87, −0,23 %). Senza filtro: 1 MSFT a 465,64 $,
  uscita allo stop a 459,64 $, circa −7,60 € (stima). Conto dei giorni fermati: 4 giorni, 3 perdite evitate
  (3,60 + 4,57 + 7,61) e 1 guadagno perso (3,05) = circa 12,70 € risparmiati.
- 2026-12-31: nessuna operazione, filtro mercato (SPY 725,35 sotto 729,15, −0,52 %). Senza filtro: 2 DDOG a 207,46 $,
  uscita allo stop a 203,41 $, circa −9,57 € (stima). Conto dei giorni fermati: 5 giorni, 4 perdite evitate
  (3,60 + 4,57 + 7,61 + 9,57) e 1 guadagno perso (3,05) = circa 22,30 € risparmiati.
  Nota: l'aggiornamento dell'elenco titoli del 31/12 non è riuscito (risposta non valida da Nasdaq Trader);
  usato quello del 24/12.

## Revisione settimanale 21–25/12/2026 (venerdì 25, Borsa chiusa per Natale)
- Settimana: 3 operazioni (MSTR −10,02, NVDA −5,67 con le regole v2; NVDA −3,74 con il filtro), 1 giorno fermo
  per il filtro (stima: −3,60 € evitati), 1 festivo. Totale −19,43 €. Capitale 454,86 € su 500.
- `sim_varianti.py` su 14 operazioni, stop largo: nei 4 giorni con il mercato forte +3,29 € (2 vinte su 4),
  negli altri 10 −28,03 €. Il filtro mercato regge, ma su 4 casi. MSTR 21/12 e NVDA 22/12 col filtro sarebbero state evitate.
- Margine minimo sul mercato (+0,2 % sopra il massimo dei primi 15 minuti di SPY): nei 4 giorni il margine era
  +0,08 % (SPCX 11/12, +2,41 €), +0,42 % (CRWD, −1,11 €), +0,33 % (ANT 18/12, +5,73 €), +0,10 % (NVDA 24/12, −3,74 €).
  Col margine: +4,62 € invece di +3,29 €, cambiando solo 2 casi (una vinta persa, una persa evitata). Prove troppo
  deboli: NON proposto, da riguardare quando i casi saranno almeno 10.
- Proposto all'utente: niente operazioni nelle mezze giornate (vigilie con chiusura alle 13:00 NY). Un solo caso
  (NVDA 24/12, −3,74 €), ma è una prassi comune: poco tempo e pochi scambi. Approvato il 25/12.

- 2027-01-01: Borsa chiusa (Capodanno), nessuna operazione. Elenco titoli aggiornato con successo.

## Revisione settimanale 28–31/12/2026 (venerdì 1/1, Borsa chiusa per Capodanno)
- Settimana: 0 operazioni. 4 giorni fermati dal filtro mercato (SPY sotto il massimo dei primi 15 minuti
  da −0,02 % a −0,52 %), 1 festivo. Capitale fermo a 454,86 € su 500.
- Stime senza filtro (`sim_senza_filtro.py`) in 5 giorni fermati finora: 4 perdite evitate (3,60 + 4,57 + 7,61 + 9,57)
  e 1 guadagno perso (3,05) = circa 22,30 € risparmiati. Insieme alle 14 operazioni vere (mercato forte: 4 casi, +3,29 €;
  mercato debole: 10 casi, −28,03 €) il filtro è sostenuto da 19 casi su 19 nel verso giusto come media, ma i casi
  col mercato forte sono ancora solo 4.
- `sim_varianti.py`: uscire dopo 30 minuti invece che a fine giornata nei 4 giorni col mercato forte darebbe −5,78 €
  invece di +3,29 €: NON proposto. Entrare subito alla rottura nei giorni col mercato forte: −1,55 € su 3 casi: NON proposto.
- Margine +0,2 % su SPY: i giorni fermati erano tutti sotto il massimo, quindi non aggiunge casi. Resta a 4, non proposto.
- Proposto all'utente (processo, non regola): nei giorni fermati dal filtro, `sim.py close` registri da solo
  l'"operazione ombra" (cosa avrebbe fatto la regola senza filtro) in un file a parte, `trader/sim/ombra.csv`,
  così il valore del filtro si misura ogni giorno con lo stesso metodo e non a mano. Nessun effetto sul capitale.

## Cose da tenere d'occhio (ipotesi, non ancora conclusioni)
- Dopo la revisione del 17/12: il target a 2 volte il rischio non è il problema (vedi sopra). Lo schema
  "sale poco e torna indietro" resta (8 volte su 11 contando IONQ), ma accorciare il target non aiuta.
- Due volte (MSTR 9/12, ANT 15/12) lo stop è stato toccato e poi il prezzo è risalito: da verificare se lo stop
  a metà del range dei primi 15 minuti è troppo stretto.
- Con un target a 2 volte il rischio basta vincere poco più di una volta su tre per non perdere
  (commissioni a parte). Finora in guadagno: 3 su 15 (1 al target, 2 a fine giornata).
- SPCX è stata scelta 3 volte su 11 nella fase da 500 € (e ANT 2 volte) (1 stop, 1 target, 1 fine giornata in guadagno):
  la regola tende a ripescare le azioni più scambiate del momento.
- Il filtro sulle notizie scarta anche articoli innocui: per esempio ha segnato come "legale" un articolo
  sui dividendi di Coca-Cola, il 7/12 ha scartato NVDA e ANT per articoli su previsioni di mercato,
  il 9/12 ha scartato SPCX per un articolo su Synopsys (un'altra azienda) e ANT per uno su Broadcom.
  Il 14/12 ne ha scartate 6 (tra cui DELL e CSCO per previsioni di mercato, AMZN per un articolo su Oracle).
  Sembra che il filtro guardi anche articoli che citano l'azienda solo di passaggio.
  Contare quanti titoli scarta così e se ne vale la pena.
