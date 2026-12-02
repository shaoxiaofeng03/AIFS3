"""Day2 流式输出 demo：同一个任务，非流式 vs 流式，对比"首字时间"。

三个观察点（对应任务卡的三问）：
1. 流式并不缩短总耗时，它缩短的是【首字延迟】——内容逐块到达，边到边打印。
2. 流式返回的不是一个完整 response，而是一串 chunk；正文在每个 chunk 的
   `choices[0].delta.content` 里（增量片段），而不是 `message.content`。
3. 模型是思考模型：正文之前会先输出 reasoning_content（思考过程，默认不可见），
   这段静默时间也算在"首字延迟"里——本 demo 用灰色把它显式打出来。

运行：cd ~/Dev/AIFS3/code/day02 && uv run python stream_chat.py
"""

import os
import time

from openai import OpenAI

client = OpenAI(
    api_key=os.environ["QWEN_API_KEY"],
    base_url="https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1",
)

MODEL = "qwen3.8-flash"
PROMPT = "为什么天空是蓝色的？分三点回答，每点一句话。"

DIM = "\033[2m"   # ANSI 灰色，用来打印"思考过程"
RESET = "\033[0m"


def run_non_stream():
    """非流式：服务器把整段答案生成完，一次性返回。"""
    print("=" * 18, "非流式", "=" * 18)
    start = time.time()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": PROMPT}],
    )
    first = time.time() - start  # 内容一口气到达：首字时间 == 总耗时
    print(resp.choices[0].message.content)
    print(f"\n[时间] 首字 {first:.2f}s | 总耗时 {first:.2f}s")
    print(f"[usage] {resp.usage}")


def run_stream():
    """流式：stream=True，服务器按 SSE 逐块推送，for 循环每到一个 chunk 就打印。"""
    print("\n" + "=" * 18, "流式", "=" * 18)
    start = time.time()
    first = None        # 第一个"可见正文"到达的时刻
    n_chunks = 0
    usage = None

    stream = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": PROMPT}],
        stream=True,
        # 流式默认不回传 usage，要显式开启；开启后最后一个 chunk 的 choices 为空、只带 usage
        stream_options={"include_usage": True},
    )

    for chunk in stream:
        n_chunks += 1
        if chunk.usage:            # 收尾的那个"空 chunk"，只有用量信息
            usage = chunk.usage
            continue
        if not chunk.choices:      # 防御：个别服务会发 choices 为空的中间块
            continue

        delta = chunk.choices[0].delta

        # 思考阶段：reasoning_content 不是 OpenAI 标准字段，用 getattr 安全取
        reasoning = getattr(delta, "reasoning_content", None)
        if reasoning:
            print(f"{DIM}{reasoning}{RESET}", end="", flush=True)

        piece = delta.content or ""   # 正文增量（没给正文的 chunk 里 content 是 None）
        if piece:
            if first is None:
                first = time.time() - start   # 掐表：第一个可见字
            print(piece, end="", flush=True)  # flush：立刻刷到终端，不等缓冲区攒满

    end = time.time() - start
    print(f"\n[chunks] 共收到 {n_chunks} 块")
    print(f"[时间] 首字 {first:.2f}s | 总耗时 {end:.2f}s")
    print(f"[usage] {usage}")


if __name__ == "__main__":
    run_non_stream()
    run_stream()
    print(
        "\n>>> 对照实验填笔记：流式的首字时间应明显小于非流式；"
        "两边总耗时接近（流式甚至略高，多了逐块的网络往返）。"
    )
