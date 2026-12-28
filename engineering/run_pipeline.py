"""Fail-closed orchestration of the published WDI snapshot and dbt project."""
from pathlib import Path
import argparse, csv, hashlib, json, shutil, subprocess, sys
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parent
def run(refresh=False):
    repo=ROOT.parent
    if refresh:
        subprocess.run([sys.executable,str(repo/"research/atlas.py")],check=True,cwd=repo)
    source=repo/"research/source.json"
    snapshot=json.loads((repo/"research/atlas.json").read_text(encoding="utf-8"))
    if hashlib.sha256(source.read_bytes()).hexdigest()!=snapshot["sha256"]:
        raise ValueError("Source fingerprint mismatch")
    seed=repo/"research/observations.csv"
    with seed.open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    expected=[{"country":x["country"],"year":str(x["year"]),"value":"" if x["value"] is None else str(x["value"])} for x in snapshot["rows"]]
    if rows!=expected: raise ValueError("Seed differs from snapshot")
    shutil.copyfile(seed,ROOT/"seeds/observations.csv")
    subprocess.run([sys.executable,"-m","dbt.cli.main","build","--project-dir",str(ROOT),"--profiles-dir",str(ROOT)],check=True,cwd=ROOT)
    import duckdb
    db=duckdb.connect(str(ROOT/"atlas.duckdb"),read_only=True)
    try:
        coverage=db.execute("select * from analytics.mart_coverage order by observation_year").fetchall()
        count=db.execute("select count(*),count(internet_pct) from analytics.fct_internet").fetchone()
        assert count==(len(rows),sum(r["value"]!="" for r in rows))
    finally: db.close()
    results=json.loads((ROOT/"target/run_results.json").read_text(encoding="utf-8"))
    manifest=json.loads((ROOT/"target/manifest.json").read_text(encoding="utf-8"))
    test_results=[r for r in results["results"] if r["unique_id"].startswith("test.")]
    assert test_results and all(r["status"]=="pass" for r in test_results)
    nodes=[{"id":n["unique_id"],"name":n["name"],"type":n["resource_type"],"depends_on":n.get("depends_on",{}).get("nodes",[])} for n in manifest["nodes"].values() if n["resource_type"] in ("model","seed")]
    report={"built_utc":datetime.now(timezone.utc).isoformat(),"source_sha256":snapshot["sha256"],"dbt_version":results["metadata"]["dbt_version"],"duckdb_version":duckdb.__version__,"rows":count[0],"observed":count[1],"tests":[{"name":r["unique_id"],"status":r["status"]} for r in test_results],"nodes":nodes,"coverage":[dict(zip(["year","expected","observed","missing","mean"],r)) for r in coverage]}
    out=repo/"engineering/build.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("BUILD VERIFIED:",count,"tests",len(test_results))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--refresh",action="store_true")
    run(p.parse_args().refresh)
