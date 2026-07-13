"""検索係: 質問に関係が深い条文を索引から探して返す(AI不使用・0円)"""
import pickle
import sys
from ingest import to_bigrams

with open("index.pkl", "rb") as f:
    _index = pickle.load(f)


def search(query: str, k: int = 3) -> list[dict]:
    """関連チャンク上位k件を返す。スコア0(=かすりもしない)は除外"""
    scores = _index["bm25"].get_scores(to_bigrams(query))
    ranked = sorted(zip(scores, range(len(scores))), reverse=True)
    hits = []
    for score, idx in ranked[:k]:
        if score <= 0:
            continue
        hit = dict(_index["chunks"][idx])
        hit["score"] = round(float(score), 2)
        hits.append(hit)
    return hits


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "タクシー代は経費になる?"
    print(f"質問: {query}")
    for h in search(query):
        print(f"  [{h['score']}] {h['source']} / {h['heading']}")
