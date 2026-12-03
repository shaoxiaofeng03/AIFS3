"""Day4 · llm_client：把前三天散落的调用逻辑收拢成一个可复用模块。

四种能力，各自只做一件事：
- make_client()  读环境变量，创建 SDK 客户端（关掉 SDK 自带重试）
- chat()         普通调用，直接返回文本
- stream_chat()  流式调用，生成器逐段 yield 文本
- safe_call()    带超时 + 指数退避重试的调用（复用 Day3 的错误分类）
- ChatSession    维护多轮 messages 历史，send() 自动 append user/assistant

运行：cd ~/Dev/AIFS3/code/day04 && uv run python demo.py

环境变量：
- OPENAI_API_KEY 或 QWEN_API_KEY（至少一个）
- OPENAI_BASE_URL（可选，默认使用千问兼容接口）
- LLM_MODEL（可选，默认 qwen3.8-flash）
"""

from __future__ import annotations

import os
import time
from collections.abc import Iterator
from typing import Any

import openai
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

# SDK 定义的消息类型：role/content 等字段有严格的字面量约束，
# 比 list[dict[str, str]] 更准确，Pylance 也能据此校验 API 参数。
Messages = list[ChatCompletionMessageParam]

# 供应商走 OpenAI 兼容协议：换模型/换供应商只改环境变量，不用动代码。
DEFAULT_BASE_URL = "https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1"
MODEL = os.environ.get("LLM_MODEL", "qwen3.8-flash")

# 懒加载的全局客户端：import 本模块时不要求 key 已经配好。
_client: OpenAI | None = None


def make_client() -> OpenAI:
    """从环境变量创建客户端。每次调用返回新实例。"""
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("QWEN_API_KEY")
    if not api_key:
        raise RuntimeError(
            "没有找到 API key：请设置 OPENAI_API_KEY 或 QWEN_API_KEY 环境变量"
        )
    base_url = os.environ.get("OPENAI_BASE_URL") or DEFAULT_BASE_URL
    return OpenAI(
        api_key=api_key,
        base_url=base_url,
        # 我们自己实现重试，关掉 SDK 自带的 2 次重试，
        # 否则实际尝试次数会翻倍，退避节奏也不受我们控制。
        max_retries=0,
    )


def _get_client() -> OpenAI:
    """进程内复用同一个客户端，避免每次调用都新建连接池。"""
    global _client
    if _client is None:
        _client = make_client()
    return _client


# ---------------------------------------------------------------- 错误分类

def is_retryable(exc: Exception) -> bool:
    """429 / 5xx / 超时 / 连接失败值得重试；其余 4xx 是请求本身写错了。"""
    if isinstance(exc, openai.APIStatusError) and exc.status_code >= 500:
        return True
    return isinstance(
        exc,
        (
            openai.RateLimitError,
            openai.APITimeoutError,
            openai.APIConnectionError,
            openai.InternalServerError,
        ),
    )


def _describe(exc: openai.APIError) -> str:
    status = getattr(exc, "status_code", None)
    return type(exc).__name__ + (f"({status})" if status else "")


# ---------------------------------------------------------------- 三种调用

def chat(messages: Messages, **kw: Any) -> str:
    """普通调用，返回助手回复的文本。**kw 透传给 SDK（temperature 等）。"""
    # model 从 kw 里取出来显式传入：SDK 的 create() 重载把 model 声明为必填关键字参数，
    # 藏在 **kw 里 Pylance 无法匹配重载，会报 "重载与提供的参数不匹配"。
    model = kw.pop("model", MODEL)
    resp = _get_client().chat.completions.create(
        model=model, messages=messages, **kw
    )
    return resp.choices[0].message.content or ""


def stream_chat(messages: Messages, **kw: Any) -> Iterator[str]:
    """流式调用，逐段 yield 文本增量。

    注意：这是生成器，第一次迭代时才真正发请求。
    流式过程中出错很难"从头重试"（前半段已经打印出去了），
    所以流式不套 safe_call；要重试请在消费端重新发起整个请求。
    """
    model = kw.pop("model", MODEL)
    kw.pop("stream", None)  # 流式由本函数决定，忽略调用方传入的 stream
    # stream=True 显式传入，才能选中 SDK 的流式重载（返回 Stream 而非 ChatCompletion）
    with _get_client().chat.completions.create(
        model=model, messages=messages, stream=True, **kw
    ) as stream:
        for chunk in stream:
            # 有些供应商会发 choices 为空的收尾块（例如带 usage 的那一块）
            if not chunk.choices:
                continue
            piece = chunk.choices[0].delta.content
            if piece:
                yield piece


def safe_call(
    messages: Messages,
    retries: int = 3,
    timeout: float = 10,
    *,
    verbose: bool = False,
    **kw: Any,
) -> str:
    """带超时 + 指数退避的普通调用，返回文本。

    retries=3 表示首次之外再重试 3 次，重试前分别等 1s、2s、4s。
    只重试"等一等可能恢复"的错误（429/5xx/超时/连接失败）；
    400/401/403/404 这类错误立即抛出，重试只会重复失败。
    """
    model = kw.pop("model", MODEL)

    for attempt in range(retries + 1):
        try:
            resp = _get_client().chat.completions.create(
                model=model, messages=messages, timeout=timeout, **kw
            )
            return resp.choices[0].message.content or ""
        except openai.APIError as exc:
            # 只接住 SDK 的 API 错误；KeyError 之类的代码 bug 应原样冒出去
            tag = _describe(exc)
            attempt_no = attempt + 1

            if not is_retryable(exc):
                if verbose:
                    print(f"  [放弃] 第 {attempt_no} 次尝试 | {tag} → 不可重试")
                raise

            if attempt == retries:
                if verbose:
                    print(f"  [放弃] 第 {attempt_no} 次尝试 | {tag} → 重试已用尽")
                raise

            delay = 2**attempt  # 1, 2, 4 ...
            if verbose:
                print(f"  [重试] 第 {attempt_no} 次尝试 | {tag} → 等 {delay}s")
            time.sleep(delay)

    # 只有 retries < 0 时循环一次都不执行。显式抛错既告诉调用方参数非法，
    # 也让类型检查器确认"所有路径都 return 或 raise"，不会返回 None。
    raise ValueError(f"retries 不能为负数：{retries}")


# ---------------------------------------------------------------- 多轮会话

class ChatSession:
    """维护 messages 历史的多轮会话。

    每轮 send() 都把新增的 user/assistant 消息追加进历史；
    下一次调用时整段历史一起发给模型，模型才能"记得"前文。
    """

    def __init__(self, system: str | None = None, model: str = MODEL):
        self.model = model
        self.messages: Messages = []
        if system:
            self.messages.append({"role": "system", "content": system})

    def send(
        self,
        text: str,
        retries: int = 3,
        timeout: float = 30,
        verbose: bool = False,
        **kw: Any,
    ) -> str:
        """发一条用户消息，返回助手回复，并把两轮消息都记进历史。"""
        self.messages.append({"role": "user", "content": text})
        try:
            reply = safe_call(
                self.messages,
                retries=retries,
                timeout=timeout,
                verbose=verbose,
                model=self.model,
                **kw,
            )
        except Exception:
            # 调用失败时撤回这条 user 消息，避免历史里留下没有回复的半轮
            self.messages.pop()
            raise

        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def reset(self) -> None:
        """清空历史（system 提示也一并清掉）。"""
        self.messages.clear()


if __name__ == "__main__":
    # 直接运行本文件时做一个最小自检：只验证配置能读到，不发网络请求。
    make_client()
    print(f"配置 OK：model={MODEL}，base_url={os.environ.get('OPENAI_BASE_URL') or DEFAULT_BASE_URL}")
    print("完整演示请运行：uv run python demo.py")