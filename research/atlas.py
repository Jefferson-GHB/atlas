"""Reproducible WDI internet adoption study; standard library only."""
import csv, hashlib, json, math, statistics, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
COUNTRIES={"COL":"Colombia","BRA":"Brasil","MEX":"México","CHL":"Chile","PER":"Perú","ECU":"Ecuador","ARG":"Argentina","CRI":"Costa Rica"}
URL="https://api.worldbank.org/v2/country/COL;BRA;MEX;CHL;PER;ECU;ARG;CRI/indicator/IT.NET.USER.ZS?format=json&date=2000:2025&per_page=1000"
def normalize(payload):
    meta,items=payload
    if meta["pages"]!=1 or meta["total"]!=208 or len(items)!=208: raise ValueError("Unexpected coverage")
    rows=[]; seen=set()
    for x in items:
        c=x["countryiso3code"]; y=int(x["date"]); v=x["value"]
        if x["indicator"]["id"]!="IT.NET.USER.ZS" or c not in COUNTRIES or not 2000<=y<=2025 or (c,y) in seen: raise ValueError("Invalid row")
        if v is not None and (not isinstance(v,(float,int)) or not math.isfinite(v) or not 0<=v<=100): raise ValueError("Invalid value")
        seen.add((c,y)); rows.append({"country":c,"year":y,"value":v})
    return sorted(rows,key=lambda x:(x["country"],x["year"]))
def linear(xs,ys,x):
    xm=statistics.mean(xs); ym=statistics.mean(ys)
    slope=sum((a-xm)*(b-ym) for a,b in zip(xs,ys))/sum((a-xm)**2 for a in xs)
    return max(0,min(100,ym+slope*(x-xm)))
def evaluate(rows):
    m={(r["country"],r["year"]):r["value"] for r in rows}; folds=[]
    for c in COUNTRIES:
        for y in range(2017,2026):
            years=list(range(y-5,y)); values=[m.get((c,k)) for k in years]; actual=m.get((c,y))
            if actual is None or any(v is None for v in values): continue
            folds.append({"country":c,"year":y,"actual":actual,"baseline":values[-1],"linear":linear(years,values,y)})
    return folds
def metrics(folds):
    if not folds: return {"n":0,"baseline_mae":None,"linear_mae":None,"baseline_rmse":None,"linear_rmse":None}
    out={"n":len(folds)}
    for model in ("baseline","linear"):
        errors=[x[model]-x["actual"] for x in folds]
        out[model+"_mae"]=statistics.mean(map(abs,errors))
        out[model+"_rmse"]=math.sqrt(statistics.mean(x*x for x in errors))
    return out
def build(raw):
    payload=json.loads(raw); rows=normalize(payload); folds=evaluate(rows)
    return {"source":URL,"indicator":"IT.NET.USER.ZS","source_updated":payload[0]["lastupdated"],"retrieved_utc":datetime.now(timezone.utc).isoformat(),"sha256":hashlib.sha256(raw).hexdigest(),"countries":COUNTRIES,"rows":rows,"folds":folds,"metrics":metrics(folds)}
def main():
    raw=urllib.request.urlopen(URL,timeout=30).read()
    data=build(raw)
    (ROOT/"source.json").write_bytes(raw)
    (ROOT/"atlas.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    with (ROOT/"observations.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["country","year","value"]); w.writeheader(); w.writerows(data["rows"])
    print(json.dumps({"source_updated":data["source_updated"],"rows":len(data["rows"]),"observed":sum(r["value"] is not None for r in data["rows"]),"metrics":data["metrics"]}))
if __name__=="__main__": main()
