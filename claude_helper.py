# 共通部品: Claudeに1回聞いて、答えの本文だけ返す
# Max/Proプラン(Claude Codeログイン)でも、APIキーでも、同じコードで動きます。
# ・プラン認証で動かす → 月次のAgent SDKクレジットから消費(従量課金なし)
# ・ANTHROPIC_API_KEY が設定されている → APIの従量課金(キーが優先される)
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage


def ask_claude(prompt: str) -> str:
    """プロンプトを送り、答えの本文だけ返す(async処理はこの中に隠す)"""

    async def _run() -> str:
        answer = ""
        async for message in query(
            prompt=prompt,
            options=ClaudeAgentOptions(
                allowed_tools=[],   # 道具は持たせない(純粋な質問応答)
                max_turns=1,        # 1往復だけ(暴走防止)
            ),
        ):
            if isinstance(message, ResultMessage) and message.result:
                answer = message.result
        return answer

    return asyncio.run(_run())


if __name__ == "__main__":
    # この部品の単体テスト(成功のサイン: AIの答えが1つ表示される)
    print(ask_claude("AIエージェントとは何か、1行で説明して"))
