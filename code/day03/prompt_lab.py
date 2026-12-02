"""Day3 Prompt 实验：同一个任务，3 种写法对比 + 温度扫描。

只改变一个变量、其他都不动，才能把输出差异归因到 prompt 写法上。
- 零样本：只有 user，模型自己决定格式
- 角色设定：system 给身份 + 硬约束（分条、每条 ≤ 20 字）
- few-shot：给 1 个"输入 → 期望输出"的示例，让模型照着抄格式

运行：cd ~/Dev/AIFS3/code/day03 && uv run python prompt_lab.py
"""

import os
import time

from openai import OpenAI

client = OpenAI(
    api_key=os.environ["QWEN_API_KEY"],
    base_url="https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1",
    # 关掉 SDK 自带重试，保证一次调用就是一次请求（错误实验里尤其重要）
    max_retries=0,
)
MODEL = "qwen3.8-flash"

SOURCE = (
    "SQL 索引是一种加速查询的数据结构。数据库为索引列维护一棵 B+ 树，"
    "查询时可以跳过全表扫描，快速定位数据位置。但索引并非越多越好："
    "每次写入都要同步维护索引，占用额外磁盘空间，并且会增加插入和更新的开销。"
    "因此应只为高频查询条件和排序字段建立索引。"
)
TASK = f"把下面这段技术说明改写成 3 条要点：\n\n{SOURCE}"


def chat(messages, **kwargs):
    """发一次请求，返回 (正文, usage)。"""
    resp = client.chat.completions.create(model=MODEL, messages=messages, **kwargs)
    return resp.choices[0].message.content.strip(), resp.usage


def show(title, messages, **kwargs):
    """跑一种写法，并打印可量化的结构指标，方便对比。"""
    print("=" * 16, title, "=" * 16)
    start = time.time()
    text, usage = chat(messages, **kwargs)
    print(text)

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    longest = max((len(line) for line in lines), default=0)
    print(
        f"\n[统计] 行数 {len(lines)} | 最长行 {longest} 字 | "
        f"耗时 {time.time() - start:.2f}s | "
        f"tokens {usage.prompt_tokens}+{usage.completion_tokens}"
    )
    print()
    return text


def prompt_styles():
    """三种写法，唯一的变量是 messages 的结构。"""

    # 1) 零样本：不告诉模型任何格式要求
    zero_shot = [
        {"role": "user", "content": TASK},
    ]

    # 2) 角色设定：system 定行为（身份 + 格式硬约束）
    role = [
        {
            "role": "system",
            "content": (
                "你是资深技术编辑。把用户给的技术说明改写成 3 条要点，"
                "必须分行，每条不超过 20 字，只输出要点本身，不要开场白。"
            ),
        },
        {"role": "user", "content": TASK},
    ]

    # 3) few-shot：给 1 个示例，assistant 消息就是"标准答案"
    few_shot = [
        {
            "role": "user",
            "content": (
                "把下面这段说明改写成 3 条要点：\n\n"
                "缓存把热点数据放在内存里，读取更快。但缓存会占内存，"
                "还可能和数据库不一致，需要设置过期时间。"
            ),
        },
        {
            "role": "assistant",
            "content": "1. 缓存用内存换读取速度\n2. 占内存且可能与数据库不一致\n3. 靠过期时间控制新鲜度",
        },
        {"role": "user", "content": TASK},
    ]

    zero = show("零样本", zero_shot)
    role_out = show("角色设定", role)
    few = show("few-shot", few_shot)

    print(">>> 对比结论（把下面三点对照输出填进笔记）")
    print("1. 零样本：格式是否稳定？有没有开场白/解释？")
    print("2. 角色设定：约束是否被遵守（3 条、每行长度）？")
    print("3. few-shot：格式是否最接近示例，且内容仍在回答本题？")
    print(f"4. 与零样本是否完全相同：角色设定 {zero == role_out} | few-shot {zero == few}")
    print()


def temperature_lab():
    """同一 prompt，temperature 0 / 0.7 / 1.2 各跑两次。

    temperature 只影响采样随机性，不改变事实知识：0 时每次都挑概率最高的词，
    输出应几乎一致；值越大，低概率词越容易被选中，输出越发散。
    """
    print("=" * 16, "温度实验", "=" * 16)
    prompt = [{"role": "user", "content": "用一句话（不超过 15 字）形容秋天。"}]

    for temp in (0, 0.7, 1.2):
        print(f"-- temperature={temp} --")
        results = []
        for i in (1, 2):
            try:
                text, usage = chat(prompt, temperature=temp)
                results.append(text)
                print(f"  第{i}次：{text}")
            except Exception as exc:
                # 有些供应商/模型不支持该参数，按要求记录报错并跳过
                print(f"  第{i}次报错：{type(exc).__name__}: {exc}")
                print("  → 供应商不支持该参数，跳过后续温度实验")
                return
        print(f"  两次是否完全相同：{'是' if results[0] == results[1] else '否'}")
    print()


if __name__ == "__main__":
    prompt_styles()
    temperature_lab()
    print(
        ">>> 观察点：temperature=0 时两次输出应基本相同；值越大越发散。"
        "如果思考模型不受影响，记录现象即可。"
    )