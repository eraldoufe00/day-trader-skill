#!/usr/bin/env python3
"""
tr_universe.py - a loose "probably on Trade Republic" filter for day-trader-skill.

Trade Republic publishes no downloadable list of what it offers, so this does
not claim to know. It removes the US listings that are very unlikely to be
there, keeps everything else, and lets you correct it by hand over time:

  rules (on Nasdaq Trader's own symbol files)
    - financial status not normal (deficient, delinquent, bankrupt...)
    - SPACs / blank-check companies ("... Acquisition Corp")
    - --strict only: Nasdaq Capital Market (the smallest Nasdaq tier)

  your two lists (one ticker per line, # for comments)
    trader/tr-include.txt  tickers you saw in the app  -> always kept
    trader/tr-exclude.txt  tickers you looked for and did not find -> always out

It starts from the skill's own trader/universe.txt (run `scan.py universe`
first), so ETFs, warrants, units, notes and test issues are already gone.
US-listed ETFs are not on Trade Republic anyway: EU retail rules need a KID.

Output: trader/universe-tr.txt, same SYMBOL|Name format, then:

    python3 trader-scanner/scan.py daily --universe trader/universe-tr.txt
    python3 trader-scanner/scan.py orb   --universe trader/universe-tr.txt

The scanner still applies its own price (>= $5) and volume filters.

Usage:
    python3 tr_universe.py                 # loose (default)
    python3 tr_universe.py --strict        # also drop Nasdaq Capital Market
    python3 tr_universe.py --offline DIR   # read nasdaqlisted.txt / otherlisted.txt from DIR

Standard library only, Python 3.8+.
"""
import argparse
import os
import re
import sys
import urllib.request

NASDAQ_URL = "https://www.nasdaqtrader.com/dynamic/SymDir/"
FILES = ("nasdaqlisted.txt", "otherlisted.txt")
UA = "Mozilla/5.0 (compatible; tr_universe/1.0)"

SPAC = re.compile(
    r"\bacquisition (corp|corporation|company|co|inc|ltd|limited|holdings)\b"
    r"|\bblank check\b|\bspac\b", re.I)
# Nasdaq "Financial Status": N normal; D deficient, E delinquent, Q bankrupt,
# G/H/J/K combinations. Anything but N is out.
BAD_STATUS = set("DEQGHJK")


def read_lines(path):
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            ln = ln.split("#", 1)[0].strip()
            if ln:
                out.append(ln)
    return out


def read_tickers(path):
    return {ln.split("|")[0].strip().upper() for ln in read_lines(path)}


def read_universe(path):
    rows = []
    for ln in read_lines(path):
        sym, _, name = ln.partition("|")
        rows.append((sym.strip().upper(), name.strip()))
    return rows


def parse_symdir(text):
    lines = [ln for ln in text.replace("\r", "").split("\n") if ln.strip()]
    hdr = [h.strip() for h in lines[0].split("|")]
    rows = {}
    for ln in lines[1:]:
        if ln.startswith("File Creation Time"):
            continue
        r = dict(zip(hdr, [c.strip() for c in ln.split("|")]))
        sym = (r.get("Symbol") or r.get("ACT Symbol") or "").upper()
        if sym:
            rows[sym] = r
    return rows


def load_symdir(offline):
    meta = {}
    for fname in FILES:
        if offline:
            with open(os.path.join(offline, fname), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        else:
            req = urllib.request.Request(NASDAQ_URL + fname, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8", "replace")
        meta.update(parse_symdir(text))
    return meta


def why_out(sym, name, meta, strict):
    """None to keep, or the reason it is dropped."""
    m = meta.get(sym, {})
    status = m.get("Financial Status", "N") or "N"
    if status in BAD_STATUS:
        return "financial status " + status
    if SPAC.search(name or m.get("Security Name", "")):
        return "SPAC / blank check"
    if strict and m.get("Market Category") == "S":
        return "Nasdaq Capital Market (--strict)"
    return None


def build(universe, meta, include, exclude, strict):
    kept, dropped = [], {}
    seen = set()
    for sym, name in universe:
        seen.add(sym)
        if sym in exclude:
            dropped["your exclude list"] = dropped.get("your exclude list", 0) + 1
            continue
        reason = None if sym in include else why_out(sym, name, meta, strict)
        if reason:
            dropped[reason] = dropped.get(reason, 0) + 1
        else:
            kept.append((sym, name))
    # tickers you confirmed that the skill's universe did not have
    for sym in sorted(include - seen - exclude):
        kept.append((sym, meta.get(sym, {}).get("Security Name", "added by you")))
    return sorted(kept), dropped


def main(argv=None):
    p = argparse.ArgumentParser(description="Loose Trade Republic filter for the scanner universe.")
    p.add_argument("--universe", default="trader/universe.txt")
    p.add_argument("--include", default="trader/tr-include.txt")
    p.add_argument("--exclude", default="trader/tr-exclude.txt")
    p.add_argument("--out", default="trader/universe-tr.txt")
    p.add_argument("--strict", action="store_true", help="also drop Nasdaq Capital Market")
    p.add_argument("--offline", metavar="DIR", help="folder with nasdaqlisted.txt and otherlisted.txt")
    a = p.parse_args(argv)

    universe = read_universe(a.universe)
    if not universe:
        print("No %s yet: run `python3 trader-scanner/scan.py universe` first." % a.universe)
        return 1
    try:
        meta = load_symdir(a.offline)
    except Exception as e:  # network or file problem: still usable with your lists
        print("Could not read Nasdaq Trader files (%s); applying name rules and your lists only." % e)
        meta = {}

    include, exclude = read_tickers(a.include), read_tickers(a.exclude)
    kept, dropped = build(universe, meta, include, exclude, a.strict)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("# probably on Trade Republic (loose filter). Correct it with tr-include / tr-exclude.\n")
        for sym, name in kept:
            fh.write("%s|%s\n" % (sym, name))

    print("Universe %d -> kept %d%s" % (len(universe), len(kept), " (strict)" if a.strict else ""))
    for reason, n in sorted(dropped.items(), key=lambda x: -x[1]):
        print("  dropped %5d  %s" % (n, reason))
    print("Your lists: %d always in, %d always out." % (len(include), len(exclude)))
    print("Wrote %s. Next: scan.py daily --universe %s" % (a.out, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
