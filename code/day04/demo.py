"""Day4 · demo：用 llm_client 跑一遍三种用法。

1. 普通调用 chat()
2. 流式输出 stream_chat()（同时记录首字/总耗时，呼应 Day2 的对照实验）
3. 连续对话 3 轮 ChatSession.send()（内部走 safe_call 的重试逻辑）

运行：cd ~/Dev/AIFS3/code/day04 && uv run python demo.py
"""

import time

from llm_client import MODEL, ChatSession, chat, stream_chat


def demo_chat() -> None:
    print("\n[1/3] 普通调用 chat()")
    start = time.perf_counter()
    reply = chat(
        [{"role": "user", "content": "用一句话解释什么是大模型的 token"}],
        temperature=0.3,
    )
    cost = time.perf_counter() - start
    print(f"  回复：{reply}")
    print(f"  耗时：{cost:.2f}s（模型 {MODEL}）")


def demo_stream() -> None:
    print("\n[2/3] 流式调用 stream_chat()")
    print("  输出：", end="", flush=True)

    start = time.perf_counter()
    first_token_at = None
    total_chars = 0

    for piece in stream_chat(
        [{"role": "user", "content": "用三句话说明流式输出的好处"}],
        temperature=0.3,
    ):
        if first_token_at is None:
            first_token_at = time.perf_counter() - start
        total_chars += len(piece)
        # flush=True：不等缓冲区攒满，立刻刷到终端，肉眼才看得到"逐字蹦出来"
        print(piece, end="", flush=True)

    total = time.perf_counter() - start
    print()  # 补一个换行
    print(f"  首字耗时：{first_token_at:.2f}s | 总耗时：{total:.2f}s | 共 {total_chars} 字")


def demo_session() -> None:
    print("\n[3/3] 连续对话 3 轮 ChatSession")

    session = ChatSession(
        system="你是一个简洁的 Python 学习助手，回答控制在两句话以内。",
        model=MODEL,
    )

    questions = [
        "我叫小林，请记住这个名字。只回复：好的",
        "我叫什么名字？",
        "那请用一句话说明：多轮对话为什么要每次都把历史 messages 一起发过去？",
    ]

    for i, question in enumerate(questions, start=1):
        print(f"\n  --- 第 {i} 轮 ---")
        print(f"  用户：{question}")
        reply = session.send(question, temperature=0.3, verbose=True)
        print(f"  助手：{reply}")
        # 每轮结束后历史里有：system + i 组 (user, assistant)
        print(f"  当前历史条数：{len(session.messages)}")

    print("\n  完整 messages 结构：")
    for msg in session.messages:
        # assistant 消息的 content 在 SDK 类型里可能缺失或不是纯文本，先收窄再打印
        content = msg.get("content")
        text = (content if isinstance(content, str) else "").replace("\n", " ")
        print(f"    {msg['role']:9} | {text[:50]}")


if __name__ == "__main__":
    demo_chat()
    demo_stream()
    demo_session()
    print("\n>>> 三种能力都验证完，模块可以交给后面的 RAG/Agent 直接复用了。")