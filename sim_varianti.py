#!/usr/bin/env python3
"""sim_varianti.py - ricalcola le operazioni simulate con varianti della regola (per le revisioni).

Per ogni operazione in trader/sim/dettagli.jsonl, con i prezzi veri da 5 minuti (Yahoo, ultimo mese):
  - ingresso tardi (ora reale) o subito alla rottura del massimo dei primi 15 minuti
  - uscita a fine giornata o dopo 30 minuti
  - con o senza filtro mercato (SPY sopra il massimo dei suoi primi 15 minuti)
Stop al minimo dei primi 15 minuti, target 2 volte il rischio, perdita max 10 EUR, capitale fisso 470 EUR.

    python3 sim_varianti.py
"""
import json, math, datetime as dt, importlib.util
spec=importlib.util.spec_from_file_location('sim','sim.py'); sim=importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
NY=sim.NY
rows=[json.loads(l) for l in open('trader/sim/dettagli.jsonl')]
cache={}
def bars(sym):
    if sym not in cache:
        r=sim.get("/v8/finance/chart/%s?range=1mo&interval=5m"%sym)["chart"]["result"][0]; q=r["indicators"]["quote"][0]
        cache[sym]=[(dt.datetime.fromtimestamp(ts,NY),*[round(q[k][i],2) for k in("open","high","low","close")]) for i,ts in enumerate(r["timestamp"]) if None not in [q[k][i] for k in("open","high","low","close")]]
    return cache[sym]
def day_bars(sym,day): return [x for x in bars(sym) if x[0].date()==day]
def orange(b): o=[x for x in b if dt.time(9,30)<=x[0].time()<dt.time(9,45)]; return max(x[2] for x in o),min(x[3] for x in o)
def simulate(b,start,e,stop,tgt,end):
    for x in b:
        if x[0]<start: continue
        if x[0]>end: break
        _,o,h,l,c=x
        if o<=stop: return o,"stop"
        if l<=stop: return stop,"stop"
        if o>=tgt: return o,"target"
        if h>=tgt: return tgt,"target"
        last=c
    return last,"tempo"
def size(e,stop,rate,cash=470):
    sh=math.floor((cash-2)*rate/e)
    while sh>1 and sh*(e-stop)/rate+2>10: sh-=1
    return sh if sh*(e-stop)/rate+2<=10 else 0
res={}
for t in rows:
    day=dt.datetime.fromisoformat(t["ora"]).date(); rate=t.get("cambio",1.0833); b=day_bars(t["titolo"],day)
    oh,ol=orange(b); flat=dt.datetime.combine(day,dt.time(15,50),NY)
    # breakout bar: first bar after 9:45 closing above OR high
    bo=next((x for x in b if x[0].time()>=dt.time(9,45) and x[4]>oh),None)
    late_e=t["ingresso"]; late_t=dt.datetime.fromisoformat(t["ora"]).replace(second=0)
    stop=math.floor(round(ol*100,6))/100
    # market filter: SPY above its OR high at entry time?
    sb=day_bars("SPY",day); soh,sol=orange(sb); spy_at=[x for x in sb if x[0]<=late_t][-1][4]
    out={"spy_ok_late": spy_at>soh}
    for name,(e,st) in {"tardi(10:30)":(late_e,late_t),"subito(rottura)":(bo[4],bo[0]+dt.timedelta(minutes=5)) if bo else (None,None)}.items():
        if e is None or e<=stop: out[name]=None; continue
        tgt=round(e+2*(e-stop),2); sh=size(e,stop,rate)
        if not sh: out[name]=("skip",); continue
        for lab,end in (("fine",flat),("30m",st+dt.timedelta(minutes=30))):
            ex,why=simulate(b,st,e,stop,tgt,end)
            out[name+" "+lab]=round(sh*(ex-e)/rate-2,2)
        out[name+" dist%"]=round(100*(e-oh)/oh,2)
    if bo:
        spy_bo=[x for x in sb if x[0]<=bo[0]][-1][4]; out["spy_ok_bo"]=spy_bo>soh
    res[t["titolo"]+" "+str(day)]=out
    print(t["titolo"],day,out)
keys=["tardi(10:30) fine","tardi(10:30) 30m","subito(rottura) fine","subito(rottura) 30m"]
for k in keys:
    v=[o.get(k) for o in res.values() if isinstance(o.get(k),float)]
    print(k, round(sum(v),2), "n",len(v),"vinte",sum(x>0 for x in v))
for k,flag in (("tardi(10:30) fine","spy_ok_late"),("subito(rottura) fine","spy_ok_bo"),("subito(rottura) 30m","spy_ok_bo")):
    v=[o.get(k) for o in res.values() if isinstance(o.get(k),float) and o.get(flag)]
    print("con filtro mercato",k, round(sum(v),2),"n",len(v),"vinte",sum(x>0 for x in v))
