#!/usr/bin/env python3
"""sim_senza_filtro.py AAAA-MM-GG - come sarebbe andata la regola in un giorno fermato dal filtro mercato.

Approssimazione: usa lo scan salvato in trader/sim/scan/, ordina per soldi scambiati a fine giornata,
entra alla chiusura della barra delle 10:25 (NY), stop al minimo dei primi 15 minuti, target 2R,
perdita max 10 EUR, cambio fisso 1,07; non rifa il controllo notizie.
"""
import json, gzip, math, datetime as dt, importlib.util, sys
spec=importlib.util.spec_from_file_location('sim','sim.py'); sim=importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
NY=sim.NY; day=sys.argv[1]
w=json.load(gzip.open('trader/sim/scan/%s.json.gz'%day,'rt'))
hits=w['hits']; info=sim.spark([h['symbol'] for h in hits]); hits.sort(key=lambda h:-info.get(h['symbol'],(0,0))[1])
rate=1.07; cash=sim.load()["cash_eur"]; d=dt.date.fromisoformat(day)
for h in hits[:40]:
    s=h['symbol']; r=sim.get("/v8/finance/chart/%s?range=5d&interval=5m"%s)["chart"]["result"][0]; q=r["indicators"]["quote"][0]
    b=[(dt.datetime.fromtimestamp(ts,NY),*[round(q[k][i],2) for k in("open","high","low","close")]) for i,ts in enumerate(r["timestamp"]) if None not in [q[k][i] for k in("open","high","low","close")]]
    b=[x for x in b if x[0].date()==d]
    e=[x for x in b if x[0].time()==dt.time(10,25)]
    if not e: continue
    e=e[0][4]; stop=math.floor(round(h['or_low']*100,6))/100
    if e<=stop: continue
    risk=e-stop; sh=math.floor((cash-2)*rate/e)
    if sh<1: continue
    while sh>1 and sh*risk/rate+2>10: sh-=1
    loss=sh*risk/rate+2; gain=sh*2*risk/rate-2
    if loss>10 or gain<loss: continue
    tgt=round(e+2*risk,2); ex=None
    for x in b:
        if x[0].time()<dt.time(10,30) or x[0].time()>dt.time(15,50): continue
        _,o,hi,lo,c=x
        if o<=stop: ex,why=o,"stop";break
        if lo<=stop: ex,why=stop,"stop";break
        if hi>=tgt: ex,why=tgt,"target";break
        ex,why=c,"fine giornata"
    print(json.dumps({"titolo":s,"azioni":sh,"ingresso":e,"stop":stop,"target":tgt,"uscita":ex,"motivo":why,"risultato_eur":round(sh*(ex-e)/rate-2,2)}))
    break
