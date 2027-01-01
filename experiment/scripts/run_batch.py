"""本実験：割り当て表の全件を、Message Batches API（料金が半額になる、まとめて処理する方式）で実行する。

使い方:
  python3 run_batch.py submit    … 全件を送信し、バッチのIDを ../data/batch_id.txt に保存
  python3 run_batch.py status    … 処理の進み具合を表示（通常は数分〜24時間以内に終わる）
  python3 run_batch.py fetch     … 終わった結果を ../data/batch_raw.jsonl に保存
途中で止めたり、結果を見てから件数を増やしたりしない（事前に決めた件数をすべて実行してから集計する）。
"""
import json, os, sys, time
import anthropic
from common import DATA, MODEL, MAX_TOKENS, load_key, read_assignments
from prompts import SYSTEM, build_user_prompt

client = anthropic.Anthropic(api_key=load_key())
id_file = os.path.join(DATA, "batch_id.txt")
cmd = sys.argv[1] if len(sys.argv) > 1 else "status"

if cmd == "submit":
    rows = read_assignments()
    reqs = [{"custom_id": r["id"],
             "params": {"model": MODEL, "max_tokens": MAX_TOKENS, "system": SYSTEM,
                        "messages": [{"role": "user", "content": build_user_prompt(r)}]}} for r in rows]
    batch = client.messages.batches.create(requests=reqs)
    open(id_file, "w").write(batch.id)
    json.dump({"batch_id": batch.id, "model": MODEL, "max_tokens": MAX_TOKENS, "n": len(reqs),
               "submitted": time.strftime("%Y-%m-%dT%H:%M:%S%z")},
              open(os.path.join(DATA, "batch_meta.json"), "w"), ensure_ascii=False, indent=2)
    print(f"{len(reqs)}件を送信しました。バッチID: {batch.id}")

elif cmd == "status":
    b = client.messages.batches.retrieve(open(id_file).read().strip())
    print(f"状態: {b.processing_status} / 件数: {b.request_counts}")

elif cmd == "fetch":
    bid = open(id_file).read().strip()
    b = client.messages.batches.retrieve(bid)
    if b.processing_status != "ended":
        sys.exit(f"まだ終わっていません（状態: {b.processing_status}）")
    out = os.path.join(DATA, "batch_raw.jsonl"); n = 0
    with open(out, "w", encoding="utf-8") as f:
        for r in client.messages.batches.results(bid):
            rec = {"id": r.custom_id, "result_type": r.result.type}
            if r.result.type == "succeeded":
                m = r.result.message
                rec.update(model=m.model, text="".join(c.text for c in m.content if c.type == "text"),
                           input_tokens=m.usage.input_tokens, output_tokens=m.usage.output_tokens)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
    print(f"{n}件の結果を保存しました: {out}")
