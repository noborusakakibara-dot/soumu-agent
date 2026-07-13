"""取り込み(ingest): 文書を「検索できる形」に変換して保存する

RAGの前半戦。docs/ の規程を読み、条文単位のかたまり(チャンク)に分割し、
検索用の索引(BM25)を作って index.pkl に保存する。
"""
import pickle
from pathlib import Path
from rank_bm25 import BM25Okapi

DOCS_DIR = Path("docs")
INDEX_FILE = "index.pkl"


def to_bigrams(text: str) -> list[str]:
    """日本語向けの簡易トークン化: 2文字ずつずらして刻む"""
    t = "".join(text.split())          # 空白・改行を除去
    return [t[i:i + 2] for i in range(len(t) - 1)]


def load_chunks() -> list[dict]:
    """規程を「## 条文」単位のチャンクに分割する"""
    chunks = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        doc_title = path.stem
        body = path.read_text(encoding="utf-8")
        for section in body.split("\n## ")[1:]:      # 先頭のタイトルは除く
            lines = section.strip().splitlines()
            heading, text = lines[0], "\n".join(lines[1:]).strip()
            chunks.append({
                "source": doc_title,        # 出典(どの規程か)
                "heading": heading,         # 条文名
                "text": text,               # 本文
            })
    return chunks


if __name__ == "__main__":
    chunks = load_chunks()
    bm25 = BM25Okapi([to_bigrams(c["heading"] + c["text"]) for c in chunks])
    with open(INDEX_FILE, "wb") as f:
        pickle.dump({"chunks": chunks, "bm25": bm25}, f)
    print(f"取り込み完了: {len(chunks)}チャンクを {INDEX_FILE} に保存しました")
    for c in chunks[:3]:
        print(f"  例: [{c['source']}] {c['heading']}")
