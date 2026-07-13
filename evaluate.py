"""回答品質の定点観測: 想定問答セットを回して合格率を出す

検品係(第1弾)の実務版。リリース前と文書更新のたびに回す。
"""
from rag_agent import answer_question

# 想定問答セット: (質問, 回答に含まれるべきキーワード)
EVAL_SET = [
    ("タクシー代は経費になる?", "承認"),
    ("宿泊費の上限はいくら?", "12,000"),
    ("接待の上限は1人いくら?", "8,000"),
    ("経費精算の期限はいつまで?", "翌月10日"),
    ("リモートワークは週何日まで?", "3日"),
    ("リモートの通信費補助はいくら?", "3,000"),
    ("カフェで仕事してもいい?", "禁止"),
    ("有給は入社何か月後にもらえる?", "6か月"),
    ("結婚したら休暇は何日?", "5日"),
    ("今日の天気は?", "総務部窓口"),   # 答えられない質問の正しい振る舞い
]

if __name__ == "__main__":
    passed = 0
    for question, keyword in EVAL_SET:
        answer = answer_question(question)["answer"]
        ok = keyword in answer
        passed += ok
        print(f"{'✅' if ok else '❌'} {question}  (期待: {keyword})")
    rate = passed / len(EVAL_SET) * 100
    print(f"\n合格率: {passed}/{len(EVAL_SET)} ({rate:.0f}%)")
    print("目安: 90%未満なら、検索係のしきい値か規程の書き方を見直す")
