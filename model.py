import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass

from openai import AsyncOpenAI

from config import settings


@dataclass
class StreamChunk:
    """统一的流式输出事件：content 为增量文本，流结束时附带 token 用量。"""

    content: str = ""
    input_tokens: int | None = None
    cache_hit_tokens: int | None = None
    cache_miss_tokens: int | None = None
    output_tokens: int | None = None


@dataclass(frozen=True)
class ModelPricing:
    """每 100 万 tokens 的单价（元）。"""

    cache_hit: float
    cache_miss: float
    output: float


# 参考单价：元 / 100 万 tokens（实际以各模型官网最新定价页为准，可按需修改）
MODEL_PRICING_PER_1M: dict[str, ModelPricing] = {
    "deepseek-chat": ModelPricing(cache_hit=0.5, cache_miss=2.0, output=8.0),
    "deepseek-reasoner": ModelPricing(cache_hit=1.0, cache_miss=4.0, output=16.0),
}


def _extract_cache_tokens(usage: object, prompt_tokens: int) -> tuple[int, int]:
    """兼容 DeepSeek 扩展字段与 OpenAI 标准字段，提取 (cache_hit, cache_miss)。"""
    ds_hit = getattr(usage, "prompt_cache_hit_tokens", None)
    ds_miss = getattr(usage, "prompt_cache_miss_tokens", None)
    if ds_hit is not None and ds_miss is not None:
        return int(ds_hit), int(ds_miss)

    details = getattr(usage, "prompt_tokens_details", None)
    cached = getattr(details, "cached_tokens", None) if details is not None else None
    cache_hit = int(cached) if cached is not None else 0
    cache_miss = max(prompt_tokens - cache_hit, 0)
    return cache_hit, cache_miss


def calculate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int,
    cache_hit_tokens: int = 0,
) -> float:
    """根据缓存命中/未命中输入 token 和输出 token 计算本次调用费用。"""
    pricing = MODEL_PRICING_PER_1M.get(model)
    if pricing is None:
        return 0.0
    cache_miss_tokens = max(input_tokens - cache_hit_tokens, 0)
    return (
        cache_hit_tokens * pricing.cache_hit
        + cache_miss_tokens * pricing.cache_miss
        + output_tokens * pricing.output
    ) / 1_000_000


def create_llm_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        timeout=settings.llm_timeout,
    )


client = create_llm_client()


async def stream_chat(
    messages: list[dict[str, str]],
    model: str | None = None,
) -> AsyncIterator[StreamChunk]:
    """调用 OpenAI 兼容的 Chat Completions 流式接口。"""
    stream = await client.chat.completions.create(
        model=model or settings.llm_model,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},
        reasoning_effort="high",
    )

    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield StreamChunk(content=chunk.choices[0].delta.content)

        # 最后一个 chunk 包含官方统计的 usage（此时 choices 通常为空列表）
        if chunk.usage is not None:
            prompt_tokens = chunk.usage.prompt_tokens
            cache_hit, cache_miss = _extract_cache_tokens(chunk.usage, prompt_tokens)
            yield StreamChunk(
                input_tokens=prompt_tokens,
                cache_hit_tokens=cache_hit,
                cache_miss_tokens=cache_miss,
                output_tokens=chunk.usage.completion_tokens,
            )


async def _smoke_test() -> None:
    messages = [{"role": "user", "content": "用一句话打个招呼。"}]
    async for event in stream_chat(messages):
        if event.content:
            print(event.content, end="", flush=True)
        if event.input_tokens is not None and event.output_tokens is not None:
            cost = calculate_cost(
                settings.llm_model,
                event.input_tokens,
                event.output_tokens,
                event.cache_hit_tokens or 0,
            )
            print(
                f"\n[usage] input={event.input_tokens} "
                f"(cache_hit={event.cache_hit_tokens}, cache_miss={event.cache_miss_tokens}), "
                f"output={event.output_tokens}, cost=¥{cost:.6f}"
            )


if __name__ == "__main__":
    asyncio.run(_smoke_test())
