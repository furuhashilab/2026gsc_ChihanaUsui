"""生の返答（JSONL）を読み取り、割り当て表と結合して、集計用の表（CSV）にする。

使い方: python3 parse_results.py [生データ.jsonl] [出力.csv]
        （既定: ../data/batch_raw.jsonl → ../data/results.csv）
形式エラーの件数と理由も表示する。エラーの回答は集計から外し、件数を記録しておく。
"""
import csv, json, os, sys
from collections import Counter
from common import DATA, LIKERT, read_assignments, parse_answer

raw = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, "batch_raw.jsonl")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DATA, "results.csv")
assign = {r["id"]: r for r in read_assignments()}
rows, errors = [], Counter()
for line in open(raw, encoding="utf-8"):
    rec = json.loads(line)
    if rec.get("result_type", "succeeded") != "succeeded":
        errors[f"API: {rec.get('result_type')}"] += 1; continue
    ans, err = parse_answer(rec["text"])
    if err:
        errors[err.split(":")[0]] += 1; continue
    a = assign[rec["id"]]
    rows.append({"id": rec["id"], "condition": a["condition"], "rep": a["rep"], "age": a["age"], "game": a["game"],
                 "direction": a["direction"], "dest": a["dest"], "distance": a["distance"], "setting": a["setting"],
                 **{k: ans[k] for k in LIKERT}, "complete": ans["complete"], "reason": ans["reason"],
                 "model": rec.get("model", ""), "input_tokens": rec.get("input_tokens", ""),
                 "output_tokens": rec.get("output_tokens", "")})

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
cnt = Counter(r["condition"] for r in rows)
print(f"有効な回答 {len(rows)}件（A {cnt['A']}件 / B {cnt['B']}件） → {out}")
print(f"除外 {sum(errors.values())}件: {dict(errors)}")
