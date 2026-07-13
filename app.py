"""Webアプリ層: ブラウザとエージェントをつなぐ(FastAPI)"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from rag_agent import answer_question

app = FastAPI(title="そうむエージェント")

MAX_QUESTION_LEN = 300   # 入力検証: 異常に長い入力は受け付けない


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION_LEN)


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
