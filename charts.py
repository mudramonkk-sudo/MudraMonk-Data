"""Daily price history for every NSE stock -> branch "charts", folder c/ (one small file per symbol).

Used by the stock chart on mudramonk.com (drag to see older prices).
- Missing files, Sundays and manual runs with FULL=1: download ~5 years of daily candles from Upstox.
- Normal weekday runs: just add today's close from stocks.json (no extra API calls).
The "charts" branch keeps only ONE commit (force-pushed), so the repo does not grow every day.
File format: {"s": "SYMBOL", "d": [[yymmdd, close], ...]} oldest first.
"""
import datetime
import gzip
import json
import os
import time
import urllib.parse
import urllib.request

T = os.environ["UPSTOX_TOKEN"].strip()
H = {"Accept": "application/json", "Authorization": "Bearer " + T, "User-Agent": "Mozilla/5.0"}
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
now = datetime.datetime.now(IST)
OUT = "out/c"
FULL = os.environ.get("FULL") == "1" or now.weekday() == 6
os.makedirs(OUT, exist_ok=True)


def sym_file(sym):
    return os.path.join(OUT, sym.replace("&", "and").replace("/", "_") + ".json")


def ymd(s):  # "2026-12-03" -> 261203
    return int(s[2:4] + s[5:7] + s[8:10])


def candles(key, years=5):
    k = urllib.parse.quote(key, safe="")
    to = now.date().isoformat()
    frm = (now.date() - datetime.timedelta(days=365 * years + 5)).isoformat()
    url = f"https://api.upstox.com/v3/historical-candle/{k}/days/1/{to}/{frm}"
    req = urllib.request.Request(url, headers=H)
    data = json.load(urllib.request.urlopen(req, timeout=40)).get("data", {}).get("candles", [])
    return [[ymd(r[0][:10]), round(r[4], 2)] for r in sorted(data, key=lambda r: r[0])]


# equity list (symbol -> instrument key), same source as fetch.py
req = urllib.request.Request("https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz",
                             headers={"User-Agent": "Mozilla/5.0"})
ins = json.loads(gzip.decompress(urllib.request.urlopen(req, timeout=120).read()))
keys = {}
for r in ins:
    if r.get("segment") == "NSE_EQ" and r.get("instrument_type") == "EQ":
        keys[r["trading_symbol"]] = r["instrument_key"]
print("equities", len(keys), "full" if FULL else "append")

# today's closes from stocks.json (symbol is column 1, "&" written as "and")
today = {}
try:
    st = json.load(open("stocks.json"))
    for r in st.get("s", []):
        today[r[1]] = r[2]
    stamp = datetime.datetime.strptime(st["updated"][:11], "%d %b %Y").date()
except Exception as e:
    print("stocks.json not usable:", repr(e)[:200])
    stamp = None
tday = ymd(stamp.isoformat()) if stamp else None

fetched = appended = failed = 0
calls = []
for sym, key in keys.items():
    f = sym_file(sym)
    have = None
    if os.path.exists(f) and not FULL:
        try:
            have = json.load(open(f))
        except Exception:
            have = None
    if have is None:
        # rate limit: Upstox allows about 500 requests a minute and 2000 per 30 minutes
        calls.append(time.time())
        if len(calls) >= 1900 and time.time() - calls[-1900] < 1800:
            time.sleep(1800 - (time.time() - calls[-1900]) + 5)
        try:
            d = candles(key)
            fetched += 1
        except Exception as e:
            failed += 1
            if failed <= 10:
                print("fail", sym, repr(e)[:150])
            time.sleep(1)
            continue
        time.sleep(0.15)
        have = {"s": sym, "d": d}
    px = today.get(sym.replace("&", "and"))
    if tday and px and (not have["d"] or have["d"][-1][0] < tday):
        have["d"].append([tday, px])
        appended += 1
    elif tday and px and have["d"] and have["d"][-1][0] == tday:
        have["d"][-1][1] = px
    if have["d"]:
        json.dump(have, open(f, "w"), separators=(",", ":"))

json.dump({"updated": now.strftime("%d %b %Y, %I:%M %p IST"), "count": len(os.listdir(OUT))},
          open("out/info.json", "w"))
print("fetched", fetched, "appended", appended, "failed", failed, "files", len(os.listdir(OUT)))
