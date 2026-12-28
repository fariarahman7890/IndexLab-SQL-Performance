import csv
import json
import random
import sqlite3
import statistics
import time
from pathlib import Path

QUERY="SELECT SUM(quantity*price_cents) FROM positions WHERE account_id=? AND trade_day>=? AND trade_day<=?"
INDEX="CREATE INDEX idx_account_day ON positions(account_id,trade_day)"
def seed_db(path,rows=100000,seed=42):
    rng=random.Random(seed)
    db=sqlite3.connect(path)
    db.execute("DROP TABLE IF EXISTS positions")
    db.execute("CREATE TABLE positions(id INTEGER PRIMARY KEY, account_id INTEGER, trade_day TEXT, quantity INTEGER, price_cents INTEGER)")
    db.executemany("INSERT INTO positions VALUES(?,?,?,?,?)",
        ((i,rng.randrange(1,501),f"2026-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}",rng.randint(1,100),rng.randint(100,99999)) for i in range(rows)))
    db.commit(); return db
def measure(db,params,repeats):
    results=[]; elapsed=[]
    for p in params:
        expected=db.execute(QUERY,p).fetchone()
        results.append(expected)
        for _ in range(repeats):
            start=time.perf_counter_ns()
            db.execute(QUERY,p).fetchone()
            elapsed.append((time.perf_counter_ns()-start)/1e6)
    return {"median_ms":statistics.median(elapsed),"p95_ms":sorted(elapsed)[max(0,(95*len(elapsed)+99)//100-1)],"measurements":len(elapsed)},results
def benchmark(path,rows=100000,repeats=5):
    if rows<1 or repeats<1: raise ValueError("positive rows and repetitions required")
    with seed_db(path,rows) as db:
        params=[(i,"2026-03-01","2026-09-30") for i in range(1,21)]
        plan_before=[r[3] for r in db.execute("EXPLAIN QUERY PLAN "+QUERY,params[0])]
        before,baseline=measure(db,params,repeats)
        start=time.perf_counter_ns();db.execute(INDEX);db.commit()
        index_ms=(time.perf_counter_ns()-start)/1e6
        plan_after=[r[3] for r in db.execute("EXPLAIN QUERY PLAN "+QUERY,params[0])]
        after,optimized=measure(db,params,repeats)
        if baseline!=optimized: raise AssertionError("query results changed after indexing")
        return {"rows":rows,"query_count":len(params),"before":before,"after":after,"plan_before":plan_before,"plan_after":plan_after,
                "result_equivalence":True,"index_build_ms":index_ms,"median_speedup":before["median_ms"]/max(after["median_ms"],1e-9),"sqlite_version":sqlite3.sqlite_version}
def save(result,output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    (output/"benchmark.json").write_text(json.dumps(result,indent=2)+chr(10))
    with (output/"benchmark.csv").open("w",newline="") as f:
        writer=csv.writer(f);writer.writerow(["stage","median_ms","p95_ms","measurements"])
        for stage in ("before","after"): writer.writerow([stage,*[result[stage][key] for key in ("median_ms","p95_ms","measurements")]])
