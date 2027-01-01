"""割り当て表（どの被験者＝AIの1回の呼び出しに、どの条件を見せるか）を作る。

・人物像12タイプ × シナリオ30通り ＝ 360通りの組み合わせ
・それぞれの組み合わせを、条件Aと条件Bに同じ数（repetitions_per_cell 回ずつ）振り分ける
  → 360 × 2 × 3 ＝ 2,160件（1条件あたり1,080件）
・実行する順番はランダムにする（乱数の種 seed を固定して、誰がやっても同じ表になるようにする）

使い方: python3 make_assignments.py [出力CSV]   （既定: ../data/assignments.csv）
"""
import csv, itertools, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
design = json.load(open(os.path.join(HERE, "..", "materials", "design.json"), encoding="utf-8"))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "assignments.csv")

P, S = design["personas"], design["scenarios"]
rows = []
for age, game, direc, dest, dist, sett in itertools.product(
        P["age"], P["game"], P["direction"], S["destination"], S["distance"], S["setting"]):
    for cond in design["conditions"]:
        for rep in range(1, design["repetitions_per_cell"] + 1):
            rows.append({
                "condition": cond,
                "rep": rep,
                "age": age["id"], "age_text": age["text"],
                "game": game["id"], "game_text": game["text"],
                "direction": direc["id"], "direction_text": direc["text"],
                "dest": dest["id"], "dest_kind": dest["kind"], "dest_name": dest["name"],
                "distance": dist["id"], "distance_text": dist["text"],
                "setting": sett["id"], "setting_text": sett["text"],
            })

rng = random.Random(design["seed"])
rng.shuffle(rows)                       # 実行順をランダムに
for i, r in enumerate(rows, 1):
    r["id"] = f"t{i:05d}"

os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
fields = ["id", "condition", "rep", "age", "game", "direction", "dest", "distance", "setting",
          "age_text", "game_text", "direction_text", "dest_kind", "dest_name", "distance_text", "setting_text"]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

n_a = sum(r["condition"] == "A" for r in rows)
print(f"{len(rows)}件を書き出しました: {out}（A {n_a}件 / B {len(rows) - n_a}件）")
