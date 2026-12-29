"""非流式工具调用实验。运行时直接请求配置的模型，会消耗 API 额度。"""

import argparse
import asyncio

from openai.types.chat import ChatCompletionMessage

from tools import TOOLS, execute_tool

DEFAULT_QUESTION = "main.py 和不存在的 missing_demo.py 合计多大？"
MAX_ROUNDS = 5
MAX_TOOL_CALLS = 8


async def ask_model(messages: list[dict]) -> ChatCompletionMessage:
    from config import settings
    from model import client

    res = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        stream=False,
        reasoning_effort="high",
        tools=TOOLS,
    )
    if not res.choices:
        raise RuntimeError("模型响应没有可用的候选消息。")
    choice = res.choices[0]
    print(f"模型 {res.model}，结束原因 {choice.finish_reason}")
    if res.usage:
        print(f"Token 用量  输入 {res.usage.prompt_tokens}，输出 {res.usage.completion_tokens}")
    if choice.finish_reason not in ("stop", "tool_calls"):
        raise RuntimeError(f"模型响应未正常结束，停止执行。原因为 {choice.finish_reason}")
    return choice.message


async def run_demo(question: str = DEFAULT_QUESTION) -> str:
    messages: list[dict] = [{"role": "user", "content": question}]
    print(f"用户提问  {question}")
    call_count = 0

    for step in range(1, MAX_ROUNDS + 1):
        print(f"\n第 {step} 轮  " + " → ".join(m["role"] for m in messages))
        reply = await ask_model(messages)
        calls = reply.tool_calls or []
        if not calls:
            if not reply.content or not reply.content.strip():
                raise RuntimeError(reply.refusal or "模型未返回回答或工具调用。")
            return reply.content

        if step == MAX_ROUNDS:
            break  # 没有下一轮可接收工具结果，避免白跑一次工具。
        if call_count + len(calls) > MAX_TOOL_CALLS:
            raise RuntimeError(f"本轮会超过 {MAX_TOOL_CALLS} 次工具调用上限。")

        # 保留完整 assistant 消息，包括 tool_calls 和 DeepSeek 的 reasoning_content。
        messages.append(reply.model_dump(exclude_none=True))
        for call in calls:
            if call.type != "function":
                raise RuntimeError(f"不支持的工具调用类型 {call.type}")
            fn = call.function
            print(f"  assistant [{call.id}] {fn.name}({fn.arguments})")
            result = execute_tool(fn.name, fn.arguments)
            call_count += 1
            # 同一轮的所有结果都回填后，再请求模型。工具报错也要对应到原 ID。
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
            print(f"  tool      [{call.id}] {result}")

    raise RuntimeError(f"已请求模型 {MAX_ROUNDS} 轮，仍未得到最终回答。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "question", nargs="?", default=DEFAULT_QUESTION, metavar="问题",
        help=f"要发送给模型的问题，默认为“{DEFAULT_QUESTION}”。",
    )
    args = parser.parse_args()
    try:
        answer = asyncio.run(run_demo(args.question))
    except RuntimeError as exc:
        parser.exit(1, f"实验中止 · {exc}\n")
    print(f"\n最终回答  {answer}")
