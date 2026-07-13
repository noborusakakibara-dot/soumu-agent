"""Webアプリ層: ブラウザとエージェントをつなぐ(FastAPI)"""
import csv
import logging
import os
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from rag_agent import answer_question

app = FastAPI(title="そうむエージェント")

MAX_QUESTION_LEN = 300   # 入力検証: 異常に長い入力は受け付けない

# 評価ログの出力先(gitignore 済み・PC 間で共有しない)。テストでは環境変数で差し替える。
FEEDBACK_LOG = os.getenv("FEEDBACK_LOG", "feedback.csv")

logger = logging.getLogger("soumu.feedback")


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION_LEN)


class FeedbackRequest(BaseModel):
    """回答への評価。監視のため低評価を後で拾う。
    質問本文は受け取らない(プライバシー配慮・ログに残さない)。"""
    rating: Literal["up", "down"]              # 役に立った / 立たなかった
    sources: list[str] = Field(default_factory=list, max_length=10)  # 出典(どの規程かの手掛かり)


@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    """稼働確認用(リリース後の監視で使う)"""
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="質問が空です")
    return answer_question(question)


@app.post("/feedback")
def feedback(req: FeedbackRequest):
    """回答への「役に立った/立たなかった」を記録する。
    低評価(down)は後で監視に使う。質問本文は一切記録しない。"""
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with open(FEEDBACK_LOG, "a", encoding="utf-8", newline="") as fp:
            # 列: 日時, 評価, 出典(質問本文は含めない)
            csv.writer(fp).writerow([ts, req.rating, " / ".join(req.sources)])
    except OSError as e:
        # ログに書けなくても利用者体験は止めない(監視側の問題として記録)
        logger.warning("フィードバックを記録できませんでした: %s", e)
        raise HTTPException(status_code=500, detail="記録に失敗しました")
    return {"status": "ok"}
