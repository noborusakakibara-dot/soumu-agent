"""Webアプリ層のテスト: LLM部分は疑似(モック)に差し替えて検証"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import claude_helper
claude_helper.ask_claude = lambda p: "深夜等に限り上長の事前承認で経費にできます。"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_healthは200を返す():
    assert client.get("/health").json() == {"status": "ok"}


def test_通常質問は回答と出典を返す():
    r = client.post("/chat", json={"question": "タクシー代は経費になる?"})
    body = r.json()
    assert r.status_code == 200
    assert "経費" in body["answer"]
    assert body["sources"]


def test_規程外の質問は窓口案内になる():
    r = client.post("/chat", json={"question": "今日の天気は?"})
    assert "総務部窓口" in r.json()["answer"]


def test_異常入力は弾く_空文字():
    assert client.post("/chat", json={"question": ""}).status_code == 422


def test_異常入力は弾く_300字超え():
    assert client.post("/chat",
                       json={"question": "あ" * 301}).status_code == 422
