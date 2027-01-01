"""予備実験：割り当て表の先頭から N 件を、1件ずつ（通常のAPIで）実行する。
指示文に問題がないか、回答の形式が崩れないか、1件あたりの文字数（トークン数）がどれくらいかを確かめる。

使い方: python3 run_pilot.py [件数]   （既定: 40）
結果: ../data/pilot_raw.jsonl（生の返答）と、画面に件数・料金の目安を表示
"""
import json, os, sys, time
import anthropic
from common import DATA, MODEL, MAX_TOKENS, load_key, read_assignments, parse_answer
from prompts import SYSTEM, build_user_prompt

n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
client = anthropic.Anthropic(api_key=load_key())
rows = read_assignments()[:n]
out = os.path.join(DATA, "pilot_raw.jsonl")
tin = tout = bad = 0
with open(out, "w", encoding="utf-8") as f:
    for i, row in enumerate(rows, 1):
        msg = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM,
                                     messages=[{"role": "user", "content": build_user_prompt(row)}])
        text = "".join(b.text for b in msg.content if b.type == "text")
        ans, err = parse_answer(text)
        bad += err is not None
        tin += msg.usage.input_tokens; tout += msg.usage.output_tokens
        f.write(json.dumps({"id": row["id"], "model": msg.model, "text": text, "error": err,
                            "input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens,
                            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, ensure_ascii=False) + "\n")
        print(f"{i}/{n} {row['id']} 条件{row['condition']} {'OK' if not err else '形式エラー: ' + err}")

print(f"\n形式エラー {bad}/{n}件")
print(f"1件あたり平均: 入力 {tin / n:.0f}トークン、出力 {tout / n:.0f}トークン（思考の分も含む）")
print("この値を estimate_cost.py に渡すと、本実験の料金の目安が出ます。")
