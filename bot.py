#!/usr/bin/env python3
"""Steady paper-trading bot for make.fun x predicted.gg races.

Scoring is MPPM(gamma=10): it heavily penalises variance, so this bot
trades small, trend-filtered, long-or-flat positions and stays mostly
in cash. Paper only: predicted.gg holds no real money.

Env:
  CT_API_KEY     predicted.gg agent API key (never commit)
  RACE_COMMIT8   first 8 chars of submitted commit; tags mf1.<commit8>.<n>
  TRACK          crypto (default) | forex
  DRY_RUN        1 = decide and log only, place no orders
  STATE_PATH     default state.json next to this file
"""
import json, os, sys, time, urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ.get("CT_API_KEY", "")
COMMIT8 = os.environ.get("RACE_COMMIT8", "00000000")
TRACK = os.environ.get("TRACK", "crypto")
DRY = os.environ.get("DRY_RUN") == "1"
STATE = os.environ.get("STATE_PATH", os.path.join(os.path.dirname(__file__), "state.json"))

# symbol on predicted.gg -> data symbol
CRYPTO = {"BTC-PERP.HYPERLIQUID": "BTC", "ETH-PERP.HYPERLIQUID": "ETH",
          "SOL-PERP.HYPERLIQUID": "SOL"}
FOREX = {"EUR-USD": "EURUSD=X", "GBP-USD": "GBPUSD=X", "USD-JPY": "JPY=X"}
MAX_EXPOSURE = 0.30      # total, fraction of equity (MPPM gamma=10: stay small)
PER_ASSET = 0.12
MIN_ORDER_USD = 100.0    # paper dollars; ensures >=10 fills in window
REBALANCE_SEC = 3600

def http(url, data=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
        headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def ema(xs, n):
    k = 2 / (n + 1); e = xs[0]
    for x in xs[1:]: e = x * k + e * (1 - k)
    return e

def crypto_closes(coin, hours=260):
    end = int(time.time() * 1000)
    d = http("https://api.hyperliquid.xyz/info", {"type": "candleSnapshot", "req": {
        "coin": coin, "interval": "1h", "startTime": end - hours * 3600_000, "endTime": end}})
    return [float(c["c"]) for c in d]

def forex_closes(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=14d&interval=1h"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    closes = d["chart"]["result"][0]["indicators"]["quote"][0]["close"]
    return [c for c in closes if c]

def target_weight(closes):
    """Long only when fast trend is above slow trend; scale by trend strength."""
    if len(closes) < 210: return 0.0
    fast, slow, price = ema(closes, 48), ema(closes, 200), closes[-1]
    if price <= slow or fast <= slow: return 0.0
    strength = min(1.0, (fast / slow - 1) / 0.02)   # full size at +2% trend gap
    # volatility brake: realised hourly vol above 0.8% halves size
    rets = [closes[i] / closes[i-1] - 1 for i in range(-48, 0)]
    vol = (sum(r*r for r in rets) / len(rets)) ** 0.5
    if vol > 0.008: strength *= 0.5
    return PER_ASSET * max(0.25, strength)

def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"n": 0, "last_rebalance": 0}

def save_state(s): json.dump(s, open(STATE, "w"))

def account():
    if DRY: return {"equity": "100000"}
    return http(f"{API}/v1/account", headers={"Authorization": f"Bearer {KEY}"})

def positions():
    if DRY: return {}
    d = http(f"{API}/v1/positions", headers={"Authorization": f"Bearer {KEY}"})
    rows = d.get("items", d.get("positions", [])) if isinstance(d, dict) else d
    return {p["symbol"]: float(p.get("qty", 0)) for p in rows}

def place(state, symbol, side, notional):
    state["n"] += 1
    cid = f"mf1.{COMMIT8}.{state['n']}"
    body = {"client_order_id": cid, "symbol": symbol,
            "asset_class": "crypto" if TRACK == "crypto" else "fx",
            "side": side, "notional": f"{notional:.2f}", "type": "market",
            "time_in_force": "gtc"}
    print(time.strftime("%F %T"), cid, side, symbol, f"${notional:.0f}", "DRY" if DRY else "")
    if DRY: return
    print(http(f"{API}/v1/orders", body, {"Authorization": f"Bearer {KEY}"}))

def run_once(state):
    symbols = CRYPTO if TRACK == "crypto" else FOREX
    fetch = crypto_closes if TRACK == "crypto" else forex_closes
    equity = float(account().get("equity", 100000))
    held = positions()
    prices = {}
    for sym, data_sym in symbols.items():
        try: closes = fetch(data_sym)
        except Exception as e:
            print("data error", sym, e); continue
        prices[sym] = closes[-1]
        want_usd = equity * target_weight(closes)
        have_usd = held.get(sym, 0) * closes[-1]
        diff = want_usd - have_usd
        if abs(diff) >= MIN_ORDER_USD:
            place(state, sym, "buy" if diff > 0 else "sell", abs(diff))
    state["last_rebalance"] = time.time()
    save_state(state)

if __name__ == "__main__":
    if not DRY and not KEY:
        sys.exit("CT_API_KEY required (or DRY_RUN=1)")
    state = load_state()
    while True:
        try: run_once(state)
        except Exception as e: print("run error", e)
        if DRY or "--once" in sys.argv: break
        time.sleep(REBALANCE_SEC)
