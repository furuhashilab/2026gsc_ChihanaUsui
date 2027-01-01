"""料金の目安を計算する。

使い方: python3 estimate_cost.py [件数] [1件あたりの入力トークン] [1件あたりの出力トークン] [1ドルあたりの円]
        （既定: 2160件、入力2500、出力1500、150円）
予備実験（run_pilot.py）で実際のトークン数が分かったら、その値で計算し直す。
料金は Anthropic の公式の料金表（2027年1月2日に確認）の、1Mトークンあたりのドル。変わることがあるので実行前に再確認する。
"""
import sys

n = int(sys.argv[1]) if len(sys.argv) > 1 else 2160
tin = float(sys.argv[2]) if len(sys.argv) > 2 else 2500
tout = float(sys.argv[3]) if len(sys.argv) > 3 else 1500
yen = float(sys.argv[4]) if len(sys.argv) > 4 else 150

PRICES = {  # モデル: (通常の入力, 通常の出力)  ※Batch APIはどちらも半額
    "Claude Fable 5.2": (8, 40),
    "Claude Opus 5.6": (4, 20),
    "Claude Sonnet 5.6": (2, 10),
    "Claude Haiku 5.5": (0.10, 0.50),
}
print(f"{n}件、1件あたり入力{tin:.0f}・出力{tout:.0f}トークン、1ドル={yen:.0f}円で計算")
print("モデル | 通常のAPI | Batch API（半額）")
for m, (pi, po) in PRICES.items():
    usd = n * (tin * pi + tout * po) / 1e6
    print(f"{m} | ${usd:.2f}（約{usd * yen:,.0f}円） | ${usd / 2:.2f}（約{usd / 2 * yen:,.0f}円）")
