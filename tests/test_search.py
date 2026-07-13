"""検索係のテスト: AIを使わないので、何度でも0円で確実に検証できる"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from rag_search import search


def test_タクシーの質問は交通費の条文が1位になる():
    hits = search("タクシー代は経費になる?")
    assert hits[0]["heading"] == "第1条 交通費"
    assert hits[0]["source"] == "経費精算規程"


def test_関係ない質問は高スコアの条文が出ない():
    hits = search("今日の天気は?")
    assert all(h["score"] < 3.0 for h in hits)


def test_リモートワーク日数の質問は実施日数の条文が1位になる():
    hits = search("リモートワークは週何日まで?")
    assert hits[0]["heading"] == "第2条 実施日数"
