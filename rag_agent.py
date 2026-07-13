"""そうむエージェント本体: 検索→回答→ガード(出典必須・答えられない時は窓口案内)"""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from claude_helper import ask_claude
from rag_search import search

MIN_SCORE = 3.0          # これ未満は「規程に載っていない」とみなす
ESCALATION = ("この質問は規程から自信を持って答えられませんでした。\n"
              "お手数ですが 総務部窓口(soumu@example.co.jp) へご確認ください。")


class QAState(TypedDict):
    question: str     # 利用者の質問
    hits: list        # 検索係が見つけた条文
    answer: str       # 回答文
    sources: list     # 出典(規程名と条文)
    confident: bool   # 自信を持って答えられたか


def retrieve(state: QAState):
    """検索係(AI不使用)"""
    hits = [h for h in search(state["question"]) if h["score"] >= MIN_SCORE]
    return {"hits": hits}


def route_after_retrieve(state: QAState):
    return "generate" if state["hits"] else "escalate"


def generate(state: QAState):
    """回答係(AI使用): 規程の該当箇所だけを根拠に答える"""
    context = "\n\n".join(
        f"【{h['source']} {h['heading']}】\n{h['text']}" for h in state["hits"])
    prompt = f"""あなたは総務部のQA担当です。以下の社内規程の抜粋だけを根拠に、
質問へ日本語で簡潔に答えてください。
規程に書かれていないことは推測せず「情報不足」とだけ書いてください。
--- 規程の抜粋 ---
{context}
--- 質問 ---
{state['question']}"""
    answer = ask_claude(prompt)
    sources = [f"{h['source']} {h['heading']}" for h in state["hits"]]
    return {"answer": answer, "sources": sources,
            "confident": "情報不足" not in answer[:20]}


def route_after_generate(state: QAState):
    return "done" if state["confident"] else "escalate"


def escalate(state: QAState):
    """答えられない時は、正直に窓口へ誘導(誤答より百倍マシ)"""
    return {"answer": ESCALATION, "sources": [], "confident": False}


builder = StateGraph(QAState)
builder.add_node("retrieve", retrieve)
builder.add_node("generate", generate)
builder.add_node("escalate", escalate)
builder.add_edge(START, "retrieve")
builder.add_conditional_edges("retrieve", route_after_retrieve,
                              {"generate": "generate", "escalate": "escalate"})
builder.add_conditional_edges("generate", route_after_generate,
                              {"done": END, "escalate": "escalate"})
builder.add_edge("escalate", END)
app = builder.compile()


def answer_question(question: str) -> dict:
    """Webアプリから呼ぶための入口関数"""
    result = app.invoke({"question": question})
    return {"answer": result["answer"], "sources": result.get("sources", [])}


if __name__ == "__main__":
    print("そうむエージェント(exit で終了)")
    while True:
        q = input("\n質問: ").strip()
        if q.lower() == "exit":
            break
        if not q:
            continue
        r = answer_question(q)
        print("回答:", r["answer"])
        if r["sources"]:
            print("出典:", " / ".join(r["sources"]))
