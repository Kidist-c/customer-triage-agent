import json
import os
import statistics
import tempfile
import time
from pathlib import Path

tmp = tempfile.mkdtemp()                      # never touch the real data
os.environ["TRIAGE_DB"] = f"{tmp}/ops.db"
os.environ["TRIAGE_MEMORY"] = f"{tmp}/memory.metta"

from triage import db  
from triage.baseline import build_baseline                           # noqa: E402  (after the env vars)
from triage.graph import build_graph          # noqa: E402

CASES = json.loads(Path("eval/cases.json").read_text(encoding="utf-8"))


def evaluate(app, name):
    rows = []
    for case in CASES:
        state = {"inquiry_id": f"{name}-{case['id']}", "customer_id": "C001",
                 "message": case["message"], "faults": case.get("faults", {})}
        start = time.perf_counter()
        path = []
        final = dict(state)
        for mode, data in app.stream(state, {"recursion_limit": 40},
                                     stream_mode=["updates", "values"]):
            if mode == "updates":
                path += list(data)
            else:
                final = data
        answered = {f["agent"] for f in final["findings"] if f["status"] == "ok"}
        answered |= {h.split(":")[2] for h in final["history"]
                     if h.startswith("replanner:escalate:")}
        expected = {"general" if c == "unclear" else c for c in case["categories"]}
        checks = {
            "handled": expected <= answered,
            "primary": final["category"] == case["categories"][0],
            "all_intents": set(final["categories"]) == set(case["categories"]),
            "urgency": final["urgency"] == case["urgency"],
            "action": final["action"] == case["action"],
            "content": case["must_include"] in final["response"],
        }
        rows.append({"id": case["id"], "type": case["type"], **checks,
                     "passed": all(checks.values()), "nodes": len(path),
                     "ms": (time.perf_counter() - start) * 1000, "path": path})
    return rows


def summary(rows):
    keys = ["primary", "all_intents", "urgency", "handled", "action", "content", "passed"]
    out = {k: f"{sum(r[k] for r in rows)}/{len(rows)}" for k in keys}
    faulty = [r for r in rows if r["type"] in ("failure", "replan")]
    out["recovery"] = f"{sum(r['passed'] for r in faulty)}/{len(faulty)}"
    out["mean_nodes"] = round(statistics.mean(r["nodes"] for r in rows), 1)
    out["median_ms"] = round(statistics.median(r["ms"] for r in rows), 1)
    return out


if __name__ == "__main__":
    db.init_db()
    results = {"agent": evaluate(build_graph(), "agent"),
               "fixed": evaluate(build_baseline(), "fixed")}
    a, f = summary(results["agent"]), summary(results["fixed"])
    print("| metric | multi-agent | fixed workflow |\n|---|---|---|")
    for key in a:
        print(f"| {key} | {a[key]} | {f[key]} |")
    for name, rows in results.items():
        print(name, "failed:", [r["id"] for r in rows if not r["passed"]])
    Path("eval/results.json").write_text(json.dumps(results, indent=2),
                                         encoding="utf-8")