#!/usr/bin/env python3
"""
sim.py - prova simulata con 500 EUR, nessun soldo vero.

Una regola fissa, sempre la stessa, sceglie al massimo un'operazione al giorno
tra le azioni trovate dallo scan del range d'apertura (scan.py orb):

  1. in ordine di soldi scambiati oggi (le piu' scambiate prima)
  2. ci deve stare almeno 1 azione intera nel capitale (tolti 2 EUR di commissioni)
  3. il prezzo di adesso deve essere sopra lo stop
     (stop = minimo del range dei primi 15 minuti, target = 2 volte il rischio;
      fino al 18/12/2026 lo stop era a meta' del range)
  4. perdita massima allo stop, commissioni comprese, entro MAX_LOSS_EUR
  5. il guadagno possibile al target, commissioni comprese, deve essere almeno
     pari alla perdita possibile allo stop (altrimenti le commissioni mangiano tutto)
  6. niente titoli con notizie delle ultime 24 ore su conti/risultati,
     cause legali, rischi (bancarotta, hack...) o sospensioni, contando solo i
     titoli di notizia che nominano davvero l'azienda o il ticker (dal 21/12/2026)
  0. (dal 23/12/2026) si opera solo se tutto il mercato sale: l'S&P 500 (SPY)
     deve essere sopra il massimo dei suoi primi 15 minuti; altrimenti nessuna operazione
  0b. (dal 28/12/2026) niente operazioni nelle mezze giornate di Borsa (chiusura alle 13:00 NY),
     prese dal calendario dello scanner (NYSE_EARLY_CLOSE in scan.py)
Ogni giorno lo scan usato viene salvato in trader/sim/scan/AAAA-MM-GG.json.gz
per poterlo ricalcolare alle revisioni.

Uscita, controllata sulle barre da 5 minuti di Yahoo dopo l'ingresso:
  - se il prezzo tocca lo stop: si esce allo stop (o al prezzo d'apertura della
    barra, se apre gia' sotto). Se nella stessa barra tocca sia stop sia target,
    si conta lo stop (scelta prudente).
  - se tocca il target: si esce al target.
  - altrimenti si esce alla chiusura della barra delle 15:50-15:55 (New York).
Commissioni: 1 EUR in entrata + 1 EUR in uscita. Cambio EUR/USD da Yahoo.

    python3 sim.py open     # dopo lo scan orb: sceglie e registra l'operazione
    python3 sim.py close    # dopo le 15:55 NY: calcola com'e' andata
    python3 sim.py status   # capitale e storico

Stato: trader/sim/state.json, storico: trader/sim/log.csv.
"""
import csv
import gzip
import re
import datetime as dt
import json
import math
import os
import subprocess
import sys
import urllib.request
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
START_CASH = 500.0
FEE = 1.0
MAX_LOSS_EUR = 10.0
STATE = "trader/sim/state.json"
LOG = "trader/sim/log.csv"
DETAILS = "trader/sim/dettagli.jsonl"
SCANS = "trader/sim/scan"
UNIVERSE = "trader/universe-tr.txt"
PHASE = "prova-500-v3"  # v2 + filtro mercato (SPY sopra il massimo dei suoi primi 15 minuti)
MARKET = "SPY"
SCANNER = ".claude/skills/trader-scanner/scan.py"


def early_closes():
    """The NYSE 1:00 p.m. early-close days, from the scanner's own calendar."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("scan", SCANNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.NYSE_EARLY_CLOSE
WATCH = "trader/watchlist.json"
NEWS = ".claude/skills/trader-news/news.py"
BAD_TAGS = {"earnings", "legal", "risk", "halt"}
UA = {"User-Agent": "Mozilla/5.0"}


def get(path):
    last = None
    for host in ("query2", "query1"):
        try:
            req = urllib.request.Request("https://%s.finance.yahoo.com%s" % (host, path), headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # try the other host
            last = e
    raise last


def fx():
    return get("/v8/finance/chart/EURUSD=X?range=1d&interval=5m")["chart"]["result"][0]["meta"]["regularMarketPrice"]


def load():
    if os.path.exists(STATE):
        with open(STATE) as fh:
            return json.load(fh)
    return {"cash_eur": START_CASH, "open": None}


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w") as fh:
        json.dump(st, fh, indent=2)


def log(row):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["data", "titolo", "azioni", "ingresso_usd", "stop_usd", "target_usd",
                        "uscita_usd", "motivo", "risultato_eur", "capitale_eur"])
        w.writerow(row)


def spark(symbols):
    out = {}
    for i in range(0, len(symbols), 20):
        d = get("/v7/finance/spark?symbols=%s&range=1d&interval=5m" % ",".join(symbols[i:i + 20]))
        for r in d["spark"]["result"]:
            m = r["response"][0]["meta"]
            p = m.get("regularMarketPrice") or 0
            out[r["symbol"]] = (p, p * (m.get("regularMarketVolume") or 0))
    return out


def names():
    out = {}
    if os.path.exists(UNIVERSE):
        with open(UNIVERSE, encoding="utf-8") as fh:
            for ln in fh:
                if "|" in ln and not ln.startswith("#"):
                    sym, name = ln.rstrip("\n").split("|", 1)
                    out[sym] = name
    return out


def name_key(name):
    """The word a headline would use for the company: 'Anthropic, PBC' -> 'anthropic'."""
    for word in re.findall(r"[A-Za-z0-9&]+", name or ""):
        if len(word) >= 3 and word.lower() not in ("the", "inc", "corp", "class", "common"):
            return word.lower()
    return None


def about(title, sym, key):
    return bool(re.search(r"\b%s\b" % re.escape(sym), title)) or bool(key and key in title.lower())


def bad_news(sym, name=None):
    key = name_key(name)
    try:
        res = subprocess.run([sys.executable, NEWS, "--tickers", sym, "--no-sec", "--no-moves",
                              "--hours", "24", "--dry-run", "--json"],
                             capture_output=True, text=True, timeout=120)
        items = json.loads(res.stdout).get("items", [])
    except Exception as e:
        return "notizie non lette (%s)" % e
    for it in items:
        if not about(it.get("title", ""), sym, key):
            continue  # the company is only mentioned in passing
        hit = BAD_TAGS.intersection(it.get("tags", []))
        if hit:
            return "notizia '%s': %s" % (",".join(sorted(hit)), it.get("title", ""))
    return None


def market_ok():
    """True when SPY is above the high of its first 15 minutes (9:30-9:45 NY)."""
    r = get("/v8/finance/chart/%s?range=1d&interval=5m" % MARKET)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    highs = [q["high"][i] for i, ts in enumerate(r["timestamp"])
             if q["high"][i] is not None
             and dt.time(9, 30) <= dt.datetime.fromtimestamp(ts, NY).time() < dt.time(9, 45)]
    price = r["meta"]["regularMarketPrice"]
    or_high = round(max(highs), 2)
    return price > or_high, round(price, 2), or_high


def cmd_open():
    st = load()
    today = dt.datetime.now(NY).date().isoformat()
    if st["open"]:
        print("C'e' gia' un'operazione aperta (%s): prima `sim.py close`." % st["open"]["titolo"])
        return 1
    if st.get("last_day") == today:
        print("Oggi la regola ha gia' deciso.")
        return 1
    with open(WATCH) as fh:
        w = json.load(fh)
    if w.get("mode") != "orb" or not str(w.get("as_of", "")).startswith(today):
        print("Manca lo scan orb di oggi: lancia prima scan.py orb --universe trader/universe-tr.txt.")
        return 1
    os.makedirs(SCANS, exist_ok=True)
    with gzip.open(os.path.join(SCANS, today + ".json.gz"), "wt", encoding="utf-8") as fh:
        json.dump(w, fh)
    half = early_closes().get(today)
    if half:
        st["last_day"] = today
        save(st)
        why = "mezza giornata di Borsa (%s, chiusura alle 13:00 NY)" % half
        log([today, "-", 0, "", "", "", "", why, 0, round(st["cash_eur"], 2)])
        print(json.dumps({"scelto": None, "motivo": why}, indent=2, ensure_ascii=False))
        return 0
    ok, spy, spy_high = market_ok()
    if not ok:
        st["last_day"] = today
        save(st)
        why = "mercato debole: SPY %.2f non sopra il massimo dei primi 15 minuti (%.2f)" % (spy, spy_high)
        log([today, "-", 0, "", "", "", "", why, 0, round(st["cash_eur"], 2)])
        print(json.dumps({"scelto": None, "motivo": why}, indent=2, ensure_ascii=False))
        return 0
    rate = fx()
    nm = names()
    hits = w["hits"]
    info = spark([h["symbol"] for h in hits])
    hits.sort(key=lambda h: -info.get(h["symbol"], (0, 0))[1])
    avail_usd = (st["cash_eur"] - 2 * FEE) * rate
    skipped = []
    for h in hits:
        sym = h["symbol"]
        price = info.get(sym, (0, 0))[0]
        if not price:
            continue
        shares = math.floor(avail_usd / price)
        if shares < 1:
            continue  # too expensive for the capital: not even listed
        stop = math.floor(round(h["or_low"] * 100, 6)) / 100  # round first: 133.89*100 = 13388.999...
        if price <= stop:
            skipped.append("%s: gia' sotto lo stop" % sym)
            continue
        risk = price - stop
        if risk < price * 0.0005:
            skipped.append("%s: stop troppo vicino" % sym)
            continue
        loss = shares * risk / rate + 2 * FEE
        while shares > 1 and loss > MAX_LOSS_EUR:
            shares -= 1
            loss = shares * risk / rate + 2 * FEE
        if loss > MAX_LOSS_EUR:
            skipped.append("%s: perdita allo stop troppo alta" % sym)
            continue
        gain = shares * 2 * risk / rate - 2 * FEE
        if gain < loss:
            skipped.append("%s: guadagno al target (%.2f EUR) sotto la perdita allo stop (%.2f EUR)" % (sym, gain, loss))
            continue
        why = bad_news(sym, nm.get(sym))
        if why:
            skipped.append("%s: %s" % (sym, why))
            continue
        target = round(price + 2 * risk + 1e-9, 2)
        st["open"] = {"data": today, "titolo": sym, "azioni": shares, "ingresso": round(price, 2),
                      "stop": stop, "target": target, "ora": dt.datetime.now(NY).isoformat(timespec="minutes"),
                      "cambio": rate, "perdita_max_eur": round(loss, 2),
                      "guadagno_target_eur": round(shares * 2 * risk / rate - 2 * FEE, 2),
                      "or_high": h["or_high"], "or_low": h["or_low"], "fase": PHASE,
                      "spy": spy, "spy_max_15min": spy_high}
        st["last_day"] = today
        save(st)
        print(json.dumps({"scelto": st["open"], "scartati": skipped[:10]}, indent=2, ensure_ascii=False))
        return 0
    st["last_day"] = today
    save(st)
    log([today, "-", 0, "", "", "", "", "nessuna azione rispetta la regola", 0, round(st["cash_eur"], 2)])
    print(json.dumps({"scelto": None, "scartati": skipped[:10]}, indent=2, ensure_ascii=False))
    return 0


def cmd_close():
    st = load()
    t = st["open"]
    if not t:
        print("Nessuna operazione aperta.")
        return 1
    res = get("/v8/finance/chart/%s?range=5d&interval=5m" % t["titolo"])["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    entry_t = dt.datetime.fromisoformat(t["ora"])
    day = entry_t.date()
    flat = dt.datetime.combine(day, dt.time(15, 50), NY)
    exit_px, why, last = None, None, None
    top = bottom = None  # highest and lowest price while the trade was open
    for i, ts in enumerate(res["timestamp"]):
        b = dt.datetime.fromtimestamp(ts, NY)
        if b.date() != day or b < entry_t.replace(second=0) or b > flat:
            continue
        o, hi, lo, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, hi, lo, c):
            continue
        # Yahoo prices are floats (127.08000183): compare in cents, as a real stop order would
        o, hi, lo, c = (round(x, 2) for x in (o, hi, lo, c))
        last = (b, c)
        top = max(top or hi, hi)
        bottom = min(bottom or lo, lo)
        if o <= t["stop"]:
            exit_px, why = o, "aperto sotto lo stop"
        elif lo <= t["stop"]:
            exit_px, why = t["stop"], "stop toccato"
        elif o >= t["target"]:
            exit_px, why = o, "aperto sopra il target"
        elif hi >= t["target"]:
            exit_px, why = t["target"], "target raggiunto"
        elif b == flat:
            exit_px, why = c, "chiusura a fine giornata (15:55)"
        if exit_px is not None:
            break
    if exit_px is None:
        now = dt.datetime.now(NY)
        if now < flat + dt.timedelta(minutes=5) and now.date() == day:
            print(json.dumps({"ancora_aperta": t, "ultimo_prezzo": last and last[1]}, indent=2))
            return 2
        if not last:
            print("Nessuna barra dopo l'ingresso: controlla a mano.")
            return 1
        exit_px, why = last[1], "ultima barra disponibile"
    rate = fx()
    pnl = t["azioni"] * (exit_px - t["ingresso"]) / rate - 2 * FEE
    st["cash_eur"] = round(st["cash_eur"] + pnl, 2)
    st["open"] = None
    save(st)
    log([t["data"], t["titolo"], t["azioni"], t["ingresso"], t["stop"], t["target"],
         round(exit_px, 2), why, round(pnl, 2), st["cash_eur"]])
    # details to learn from later: how close it got to the target and to the stop
    risk = t["ingresso"] - t["stop"]
    detail = dict(t, uscita=round(exit_px, 2), motivo=why, risultato_eur=round(pnl, 2),
                  massimo=top, minimo=bottom,
                  verso_target_pct=top and round(100 * (top - t["ingresso"]) / (t["target"] - t["ingresso"])),
                  verso_stop_pct=bottom and round(100 * (t["ingresso"] - bottom) / risk))
    with open(DETAILS, "a") as fh:
        fh.write(json.dumps(detail, ensure_ascii=False) + "\n")
    print(json.dumps({"titolo": t["titolo"], "uscita": round(exit_px, 2), "motivo": why,
                      "risultato_eur": round(pnl, 2), "capitale_eur": st["cash_eur"]}, indent=2, ensure_ascii=False))
    return 0


def cmd_status():
    st = load()
    rows = []
    if os.path.exists(LOG):
        with open(LOG) as fh:
            rows = list(csv.DictReader(fh))
    trades = [r for r in rows if r["titolo"] != "-"]
    wins = sum(1 for r in trades if float(r["risultato_eur"]) > 0)
    print(json.dumps({"capitale_eur": st["cash_eur"], "partenza_eur": START_CASH,
                      "operazioni": len(trades), "in_guadagno": wins,
                      "giorni_senza_operazione": len(rows) - len(trades),
                      "aperta": st["open"]}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    sys.exit({"open": cmd_open, "close": cmd_close, "status": cmd_status}[cmd]())
