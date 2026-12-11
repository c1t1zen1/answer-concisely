"""Recompute every table in BENCHMARK.md from the raw results.

usage: python3 benchmark/summarize.py [heldout1|heldout2|heldout3|dev-screen7 ...]
Standard library only. Reads benchmark/results/<set>/<case>.jsonl.
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sets = sys.argv[1:] or ["heldout3", "dev-screen7", "heldout2", "heldout1"]
ORDER = {"none": 0, "concise_style": 1, "ac_v1": 2, "caveman": 3, "ac_v2": 4, "ac_v3": 5, "v4b": 6, "ac_v4": 7}
MODELS = {"opus": 0, "sonnet": 1, "haiku": 2}

for s in sets:
    rows = [json.loads(l) for f in sorted((HERE / "results" / s).glob("*.jsonl"))
            for l in f.read_text().splitlines() if l.strip()]
    by = defaultdict(list)
    for r in rows:
        by[(r["model"], r["arm"])].append(r)
    print(f"\n## {s}  ({len(rows)} graded runs)\n")
    print("| model | arm | runs | chat reply tokens (mean) | coding reply tokens (mean) | checks passed | runs with a flagged error | clarity | right length |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for (m, a) in sorted(by, key=lambda k: (MODELS[k[0]], ORDER[k[1]])):
        R = by[(m, a)]
        qa = [r["reply_tokens_o200k"] for r in R if r["kind"] == "qa"]
        code = [r["reply_tokens_o200k"] for r in R if r["kind"] != "qa"]
        passed = sum(c["passed"] for r in R for c in r["checks"])
        total = sum(len(r["checks"]) for r in R)
        err = sum(1 for r in R if r["errors"])
        print(f"| {m} | {R[0]['arm_label']} | {len(R)} | {st.mean(qa):.1f} | {(f"{st.mean(code):.1f}" if code else "–")} | "
              f"{passed}/{total} | {err} | {st.mean(r['clarity'] for r in R):.2f} | {st.mean(r['right_length'] for r in R):.2f} |")
