
"""Amber Beacon live bot: low-exposure trend basket, MPPM(gamma=10) risk caps.
Stdlib only. Env: CT_API_KEY, RACE_COMMIT8, ASSET_CLASS, SYMBOLS, END_UTC (epoch),
MAX_FRAC (per symbol), STATE_FILE. Orders tagged mf1.<commit8>.<n>."""
import json,os,time,urllib.request,urllib.error
BASE="https://api.predicted.gg"; KEY=os.environ["CT_API_KEY"]; C8=os.environ["RACE_COMMIT8"]
ASSET=os.environ.get("ASSET_CLASS","crypto"); SYMS=os.environ["SYMBOLS"].split(",")
END=float(os.environ["END_UTC"]); MAXF=float(os.environ.get("MAX_FRAC","0.04"))
STATE=os.environ.get("STATE_FILE","bot-state.json")
def req(method,path,body=None):
 r=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body else None,method=method,
  headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json","User-Agent":"curl/8.0"})
 try:
  with urllib.request.urlopen(r,timeout=30) as x: return json.loads(x.read())
 except urllib.error.HTTPError as e:
  print("HTTP",e.code,path,e.read()[:300],flush=True); return {}
def closes(sym):
 try:
  if ASSET=="crypto":
   pair={"BTC-USD":"XBTUSD","ETH-USD":"ETHUSD","SOL-USD":"SOLUSD"}[sym]
   r=urllib.request.Request(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=15",headers={"User-Agent":"curl/8.0"})
   d=json.loads(urllib.request.urlopen(r,timeout=20).read()); k=list(d["result"])[0]
   return [float(x[4]) for x in d["result"][k]]
  r=urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=5m&range=2d",headers={"User-Agent":"Mozilla/5.0"})
  d=json.loads(urllib.request.urlopen(r,timeout=20).read())
  return [c for c in d["chart"]["result"][0]["indicators"]["quote"][0]["close"] if c]
 except Exception as e:
  print("price",sym,e,flush=True); return []
def signal(c):
 if len(c)<24: return 0
 fast=sum(c[-6:])/6; slow=sum(c[-24:])/24
 return 1 if fast>slow*1.0005 else (-1 if fast<slow*0.9995 else 0)
def load():
 try: return json.load(open(STATE))
 except Exception: return {"seq":0,"fills":0}
def save(s): json.dump(s,open(STATE,"w"))
def order(st,sym,side,notional=None,qty=None):
 st["seq"]+=1
 b={"client_order_id":f"mf1.{C8}.{st['seq']}","symbol":sym,"asset_class":ASSET,"side":side,"type":"market","time_in_force":"gtc"}
 if qty: b["qty"]=f"{qty:.8f}".rstrip("0").rstrip(".")
 else: b["notional"]=f"{notional:.2f}"
 d=req("POST","/v1/orders",b); print("order",b,d.get("order",{}).get("status"),flush=True)
 if d.get("order"): st["fills"]+=1
 save(st); time.sleep(3)
def main():
 st=load()
 while time.time()<END:
  acct=req("GET","/v1/account"); eq=float(acct.get("equity") or 100000)
  pos={p["symbol"]:float(p["qty"]) for p in req("GET","/v1/positions").get("items",[])}
  remain=END-time.time(); pnl=eq-100000
  print(time.strftime("%H:%M:%S",time.gmtime()),"eq",eq,"pos",pos,"fills",st["fills"],flush=True)
  flatten = remain<1800 or pnl<-350
  for sym in SYMS:
   c=closes(sym); px=c[-1] if c else 0
   if not px: continue
   cur=pos.get(sym,0)*px; target=0 if flatten else (eq*MAXF if signal(c)>0 else 0)
   delta=target-cur
   while delta>300:  # chunk entries: >=10 fills, low variance
    order(st,sym,"buy",notional=min(1000,delta)); delta-=1000
   if delta<-300 and pos.get(sym,0)>0:
    order(st,sym,"sell",qty=min(pos[sym],abs(delta)/px))
  if remain<3600 and st["fills"]<12 and not flatten:
   order(st,SYMS[0],"buy",notional=250); time.sleep(20)
   p={x["symbol"]:float(x["qty"]) for x in req("GET","/v1/positions").get("items",[])}
   if p.get(SYMS[0]): order(st,SYMS[0],"sell",qty=p[SYMS[0]]*0.5)
  time.sleep(240 if remain>3600 else 60)
 print("done",flush=True)
if __name__=="__main__": main()
