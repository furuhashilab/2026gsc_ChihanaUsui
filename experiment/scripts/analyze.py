"""結果の集計と、事前に決めた基準による判定。

使い方: python3 analyze.py [results.csv]   （既定: ../data/results.csv）

判定の基準（実験計画書で事前に決めたもの。結果を見てから変えない）:
  「また遊びたい（replay）」と「ゲームとしての評価（game_rating）」の両方で、
   条件A（非公開）の平均が条件B（公開）より有意に高く（ウェルチのt検定、両側、有意水準5%）、
   かつ差が0.5点以上 → 仮説を支持
"""
import csv, math, os, sys
from collections import defaultdict
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "results.csv")
rows = list(csv.DictReader(open(path, encoding="utf-8")))
A = [r for r in rows if r["condition"] == "A"]; B = [r for r in rows if r["condition"] == "B"]

LABEL = {"replay": "また遊びたい", "game_rating": "ゲームとしての評価", "anxiety": "不安", "hassle": "めんどうさ",
         "difficulty": "難しさ", "curiosity": "ワクワク感"}
ROLE = {"replay": "主指標", "game_rating": "主指標", "anxiety": "副指標", "hassle": "副指標",
        "difficulty": "副指標", "curiosity": "探索的指標"}
MIN_DIFF, ALPHA = 0.5, 0.05


def compare(key, a_rows, b_rows):
    a = [int(r[key]) for r in a_rows]; b = [int(r[key]) for r in b_rows]
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    t = stats.ttest_ind(a, b, equal_var=False)
    u = stats.mannwhitneyu(a, b, alternative="two-sided")
    va, vb = stats.tvar(a), stats.tvar(b)
    sp = math.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2))
    d = (ma - mb) / sp if sp else float("nan")
    se = math.sqrt(va / len(a) + vb / len(b))
    df = (va / len(a) + vb / len(b)) ** 2 / ((va / len(a)) ** 2 / (len(a) - 1) + (vb / len(b)) ** 2 / (len(b) - 1))
    q = stats.t.ppf(0.975, df); diff = ma - mb
    return dict(ma=ma, mb=mb, diff=diff, lo=diff - q * se, hi=diff + q * se, p=t.pvalue, p_u=u.pvalue, d=d)


print(f"有効な回答: A（非公開）{len(A)}件 / B（公開）{len(B)}件\n")
print("指標 | 役割 | A平均 | B平均 | 差(A−B) [95%信頼区間] | p（t検定） | p（U検定） | 効果量d")
res = {}
for k in LABEL:
    c = compare(k, A, B); res[k] = c
    print(f"{LABEL[k]} | {ROLE[k]} | {c['ma']:.2f} | {c['mb']:.2f} | {c['diff']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}] "
          f"| {c['p']:.4f} | {c['p_u']:.4f} | {c['d']:+.2f}")

# 最後まで続けるか（予想される離脱率）
def rate(rs): return sum(r["complete"] == "no" for r in rs) / len(rs)
na, nb = sum(r["complete"] == "no" for r in A), sum(r["complete"] == "no" for r in B)
chi = stats.chi2_contingency([[na, len(A) - na], [nb, len(B) - nb]])
ra, rb = rate(A), rate(B); se = math.sqrt(ra * (1 - ra) / len(A) + rb * (1 - rb) / len(B))
print(f"\n予想される離脱率（最後まで続けない）: A {ra:.1%} / B {rb:.1%} 差 {ra - rb:+.1%} "
      f"[{ra - rb - 1.96 * se:+.1%}, {ra - rb + 1.96 * se:+.1%}] p={chi.pvalue:.4f}")

ok = all(res[k]["p"] < ALPHA and res[k]["diff"] >= MIN_DIFF for k in ("replay", "game_rating"))
print("\n【判定】", "仮説を支持する" if ok else "仮説を支持しない（基準を満たさない）")
for k in ("replay", "game_rating"):
    c = res[k]
    print(f"  {LABEL[k]}: 差 {c['diff']:+.2f}（基準 +{MIN_DIFF}以上） p={c['p']:.4f}（基準 {ALPHA}未満）")

# 目的地の種類・距離・場面・人物像ごとの差（探索的な分析）
print("\n【条件ごとの差（A−B）】 ※探索的な分析。ここから新しい仮説を考える")
for factor in ("dest", "distance", "setting", "age", "game", "direction"):
    groups = defaultdict(lambda: {"A": [], "B": []})
    for r in rows: groups[r[factor]][r["condition"]].append(r)
    for g, v in groups.items():
        if v["A"] and v["B"]:
            a1, b1 = compare("replay", v["A"], v["B"]), compare("game_rating", v["A"], v["B"])
            print(f"  {factor}={g}: また遊びたい {a1['diff']:+.2f}（p={a1['p']:.3f}） / "
                  f"ゲームとしての評価 {b1['diff']:+.2f}（p={b1['p']:.3f}）  n=A{len(v['A'])},B{len(v['B'])}")
