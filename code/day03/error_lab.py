"""Day3 错误处理实验：把调用包成带超时、会指数退避重试的 safe_call。

错误分类（核心：不是所有错误都值得重试）：
- 429 RateLimitError / 5xx InternalServerError → 服务端暂时不行，等一等再试
- APITimeoutError / APIConnectionError        → 网络问题，等一等再试
- 400 BadRequestError / 401 / 403 / 404 / 422 → 请求本身错了，重试只会重复失败

退避策略：第 n 次重试前等 2**(n-1) 秒 → 1s、2s、4s。立即重试会把限流打成雪崩。

运行：cd ~/Dev/AIFS3/code/day03 && uv run python error_lab.py
"""

import os
import time
from types import SimpleNamespace
from unittest.mock import patch

try:
    import httpx2 as httpx  # 本环境的 SDK 依赖 httpx2；标准版 SDK 里是 httpx，用法一致
except ModuleNotFoundError:
    import httpx
import openai
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["QWEN_API_KEY"],
    base_url="https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1",
    # 关键：SDK 默认自带 2 次重试，不关掉的话"重试次数"会和你写的不一致，
    # 错误实验就没法观察自己的退避逻辑。
    max_retries=0,
)
MODEL = "qwen3.8-flash"
MESSAGES = [{"role": "user", "content": "回复 ok"}]


def is_retryable(exc: Exception) -> bool:
    """判断异常是否值得重试。"""
    # 5xx：服务端过载/故障，稍后可能恢复
    if isinstance(exc, openai.APIStatusError) and exc.status_code >= 500:
        return True
    # 429 限流、超时、连接失败
    return isinstance(
        exc,
        (
            openai.RateLimitError,
            openai.APITimeoutError,
            openai.APIConnectionError,
            openai.InternalServerError,
        ),
    )


def safe_call(messages, retries=3, timeout=10, *, model=MODEL, **params):
    """带超时 + 重试的调用。成功返回 ChatCompletion；失败抛最后一次异常。

    retries=3 表示首次之外再重试 3 次，重试前分别等待 1s、2s、4s。
    **params 透传给 SDK（例如 temperature），方便做参数错误实验。
    """
    for attempt in range(retries + 1):
        try:
            return client.chat.completions.create(
                model=model,
                messages=messages,
                timeout=timeout,
                **params,
            )
        except openai.APIError as exc:
            # 只接住 SDK 的 API 错误；代码 bug（KeyError 等）应原样冒出去
            status = getattr(exc, "status_code", None)
            tag = type(exc).__name__ + (f"({status})" if status else "")
            attempt_no = attempt + 1

            if not is_retryable(exc):
                print(f"  [放弃] 第 {attempt_no} 次尝试 | {tag} → 不可重试，直接抛出")
                raise

            if attempt == retries:
                print(f"  [放弃] 第 {attempt_no} 次尝试 | {tag} → 重试 {retries} 次仍失败")
                raise

            delay = 2**attempt  # 1, 2, 4
            print(f"  [重试] 第 {attempt_no} 次尝试 | {tag} → 等 {delay}s 后重试")
            time.sleep(delay)


def demo_normal():
    print("\n[1/5] 正常调用（预期一次成功）")
    start = time.time()
    resp = safe_call(MESSAGES, retries=3, timeout=10)
    print(f"  成功：{resp.choices[0].message.content!r} | 耗时 {time.time() - start:.2f}s")


def demo_timeout():
    print("\n[2/4] 超时：timeout=0.001, retries=3（预期 1s→2s→4s 后抛出）")
    try:
        safe_call(MESSAGES, retries=3, timeout=0.001)
    except openai.APITimeoutError as exc:
        print(f"  最终捕获：{type(exc).__name__} → 可重试但次数用尽")
    except openai.APIConnectionError as exc:
        print(f"  最终捕获：{type(exc).__name__}（连接阶段就超时/失败，同样可重试）")
    except openai.APIError as exc:
        print(f"  最终捕获：{type(exc).__name__}: {exc}")


def demo_bad_request():
    print("\n[3/5] 400：temperature=5 越界, retries=3（预期第 1 次就放弃，不等待）")
    try:
        safe_call(MESSAGES, retries=3, timeout=10, temperature=5)
    except openai.BadRequestError as exc:
        print(f"  最终捕获：{type(exc).__name__}({exc.status_code}) → 参数错了，重试无用")
        print(f"  错误信息：{exc.message}")


def demo_wrong_model():
    # 任务卡预期"错误 model 名 → 400"，但本供应商实测返回 404。
    # 两者都属于"不可重试"，处理方式相同；记录实测结果，别硬套预期。
    print("\n[4/5] 错误 model 名, retries=3（实测 404，不是 400）")
    try:
        safe_call(MESSAGES, retries=3, timeout=10, model="qwen-model-not-exist")
    except openai.NotFoundError as exc:
        print(f"  最终捕获：{type(exc).__name__}({exc.status_code}) → 同样是不可重试")
        print(f"  错误信息：{exc.message}")
    except openai.APIStatusError as exc:
        print(f"  最终捕获：{type(exc).__name__}({exc.status_code}) → 不可重试")


def _fake_rate_limit() -> openai.RateLimitError:
    """构造一个本地 429 异常，不用真去触发供应商限流。"""
    request = httpx.Request("POST", "https://example.com/v1/chat/completions")
    response = httpx.Response(429, request=request)
    return openai.RateLimitError("模拟 429 限流", response=response, body=None)


def demo_mock_429():
    print("\n[5/5] 模拟 429：第 1 次 429，第 2 次成功（预期等 1s 后恢复）")
    fake_ok = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))],
        usage=None,
    )
    with patch.object(
        client.chat.completions,
        "create",
        side_effect=[_fake_rate_limit(), fake_ok],
    ) as mocked:
        resp = safe_call(MESSAGES, retries=3, timeout=10)
        print(f"  恢复成功：{resp.choices[0].message.content!r}（共尝试 {mocked.call_count} 次）")


if __name__ == "__main__":
    demo_normal()
    demo_timeout()
    demo_bad_request()
    demo_wrong_model()
    demo_mock_429()
    print(
        "\n>>> 结论：429/5xx/超时/连接错误 → 退避重试；400/401/403/404/422 → 立即抛出。"
        "把 timeout 和 400 的实际表现填进任务卡笔记区。"
    )