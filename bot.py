#!/usr/bin/env python3
import json, os, time, urllib.request
API="https://api.predicted.gg"; KEY=os.environ["CT_API_KEY"]
COMMIT8=os.environ["RACE_COMMIT8"]; SYMS=["BTC-PERP.HYPERLIQUID","ETH-PERP.HYPERLIQUID","SOL-PERP.HYPERLIQUID"]
TARGET=0.024; TRANCHE=600.0; STATE=os.path.join(os.path.dirname(__file__),"state.json")
def http(path,body=None):
    r=urllib.request.Request(API+path,data=json.dumps(body).encode() if body else None,headers={"Content-Type":"application/json","Authorization":f"Bearer {KEY}"})
    return json.loads(urllib.request.urlopen(r,timeout=30).read())
def main():
    st=json.load(open(STATE)) if os.path.exists(STATE) else {"n":0}
    while True:
        try:
            eq=float(http("/v1/account").get("equity",100000))
            pos={p["symbol"]:float(p.get("qty",0)) for p in http("/v1/positions").get("items",[])}
            acted=False
            for s in SYMS:
                if st.get(s,0)<TARGET*eq:
                    st["n"]+=1; cid=f"mf1.{COMMIT8}.{st['n']}"
                    body={"client_order_id":cid,"symbol":s,"asset_class":"crypto","side":"buy","notional":f"{TRANCHE:.2f}","type":"market","time_in_force":"gtc"}
                    print(time.strftime("%F %T"),cid,s,http("/v1/orders",body),flush=True)
                    st[s]=st.get(s,0)+TRANCHE; acted=True; break
            json.dump(st,open(STATE,"w")); time.sleep(360 if acted else 3600)
        except Exception as e:
            print("error",e,flush=True); time.sleep(120)
if __name__=="__main__": main()
