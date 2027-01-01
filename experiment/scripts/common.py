"""APIの呼び出しと回答の読み取りで共通に使う部品。"""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

# 使うモデル。実行前に、研究室と相談して決めたものに書き換える。
# 例: "claude-opus-5-6"（Opus 5.6）、"claude-fable-5-2"（Fable 5.2）。正確なIDはAnthropicの資料で確認すること。
MODEL = os.environ.get("EXP_MODEL", "claude-opus-5-6")
MAX_TOKENS = int(os.environ.get("EXP_MAX_TOKENS", "2000"))


def load_key():
    """APIキーは、リポジトリの外のファイル（既定: ~/anthropic_api_key.txt）か環境変数から読む。
    キーをリポジトリに入れたり、GitHubに上げたりしないこと。"""
    k = os.environ.get("ANTHROPIC_API_KEY")
    if k:
        return k.strip()
    path = os.environ.get("EXP_KEY_FILE", os.path.expanduser("~/anthropic_api_key.txt"))
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def read_assignments(path=None):
    path = path or os.path.join(DATA, "assignments.csv")
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


LIKERT = ["replay", "game_rating", "anxiety", "hassle", "difficulty", "curiosity"]


def parse_answer(text):
    """AIの返答からJSONを取り出し、形式を確かめる。問題があれば (None, 理由) を返す。"""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None, "JSONが見つからない"
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        return None, f"JSONとして読めない: {e}"
    for k in LIKERT:
        v = d.get(k)
        if not isinstance(v, int) or not 1 <= v <= 7:
            return None, f"{k} が1〜7の整数でない: {v!r}"
    if d.get("complete") not in ("yes", "no"):
        return None, f"complete が yes/no でない: {d.get('complete')!r}"
    if not isinstance(d.get("reason"), str):
        return None, "reason がない"
    return d, None
