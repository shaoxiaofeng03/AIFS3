"""Day2 多轮对话 CLI：亲手实现"记得上一轮"。

核心认知（任务卡三问）：
1. API 是无状态的，服务器根本不记得你上一轮说了什么。
   所谓"记忆"，就是本地维护 messages 列表，每轮把【全部历史】重发一遍。
2. `assistant` 角色的消息不是服务器存的，是【你自己】把上一轮的回答拼回去的。
3. 代价：第 N 轮的 prompt_tokens ≈ system + 前 N-1 轮全部内容 —— 越聊越贵、越聊越慢，
   本 demo 每轮打印 usage，观察它怎么涨。

运行：cd ~/Dev/AIFS3/code/day02 && uv run python chat_cli.py
输入 exit 退出。
"""

import os

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from openai.types.completion_usage import CompletionUsage

client = OpenAI(
    api_key=os.environ["QWEN_API_KEY"],
    base_url="https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1",
)

MODEL = "qwen3.8-flash"

# "记忆"就是这个列表本身。system 消息放最前面，定义助手的行为。
# 类型标注很有必要：不标的话 Pylance 会把这个列表推断成 list[dict[str, str]]，
# 而 create() 期望的是 ChatCompletionMessageParam（一组 TypedDict），
# dict[str, str] 满足不了它里面 role: Literal["user"] 这类精确要求 → reportCallIssue。
messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": "你是简洁的中文助手，每次回答不超过两句话。"},
]

turn = 0
while True:
    try:
        user_input = input("\n你 > ").strip()
    except (EOFError, KeyboardInterrupt):  # Ctrl+D / Ctrl+C 也算退出
        print("\n再见！")
        break

    if not user_input:
        continue
    if user_input.lower() in {"exit", "quit"}:
        print("再见！")
        break

    turn += 1
    # ① 用户这句话进历史
    messages.append({"role": "user", "content": user_input})

    # ② 把"全部历史"重发一遍，流式取回回答（stream=False 也行，见 stream_chat.py）
    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},  # 流式想要 usage，必须显式开
    )

    print("AI > ", end="", flush=True)
    parts = []       # 逐块收集正文，循环结束后拼成完整回答
    # 明确标注"可能是 None"：只有收到带 usage 的收尾 chunk 才会被赋值
    usage: CompletionUsage | None = None
    for chunk in stream:
        if chunk.usage:                      # 收尾空 chunk 带 usage
            usage = chunk.usage
            continue
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content or ""  # 思考阶段的 content 是 None，跳过
        if piece:
            parts.append(piece)
            print(piece, end="", flush=True)
    print()

    # ③ 模型的回答也写回历史 —— assistant 消息就是这么来的（不是服务器存的！）
    messages.append({"role": "assistant", "content": "".join(parts)})

    # ④ 本轮成本：prompt_tokens 每轮都在涨，涨的是"你自己重发的历史"
    # usage 声明了 | None，用之前必须判空——万一服务端没按 include_usage 回传也不会崩
    if usage is None:
        print(f"[第{turn}轮] 历史共{len(messages)}条消息（本轮未收到 usage）")
    else:
        print(
            f"[第{turn}轮] prompt_tokens={usage.prompt_tokens}"
            f" | completion_tokens={usage.completion_tokens}"
            f" | 历史共{len(messages)}条消息"
        )

print(f"\n本次共聊 {turn} 轮，最终历史 {len(messages)} 条。再见！")
