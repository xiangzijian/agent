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
    output_tokens: int | None = None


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
    )

    async for chunk in stream:
        # 最后一个 chunk 通常包含 usage，且 choices 可能为空列表
        if chunk.usage is not None:
            yield StreamChunk(
                input_tokens=chunk.usage.prompt_tokens,
                output_tokens=chunk.usage.completion_tokens,
            )
            continue

        if chunk.choices and chunk.choices[0].delta.content:
            yield StreamChunk(content=chunk.choices[0].delta.content)


async def _smoke_test() -> None:
    messages = [{"role": "user", "content": "用一句话打个招呼。"}]
    async for event in stream_chat(messages):
        if event.content:
            print(event.content, end="", flush=True)
        if event.input_tokens is not None:
            print(
                f"\n[usage] input_tokens={event.input_tokens}, "
                f"output_tokens={event.output_tokens}"
            )


if __name__ == "__main__":
    asyncio.run(_smoke_test())
