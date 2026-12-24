from contextlib import asynccontextmanager
import json
import logging
from pathlib import Path
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from config import settings
from model import calculate_cost, stream_chat
from redis_store import ChatHistoryStore, create_redis_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FRONTEND_DIR = Path(__file__).parent / "frontend"

redis_client = create_redis_client()
history_store = ChatHistoryStore(redis_client)

DEFAULT_SYSTEM_PROMPT = "你是一个专业、简洁的中文技术助手。"


@asynccontextmanager
async def lifespan(_: FastAPI):
    await redis_client.ping()
    logger.info("Redis connected: %s", settings.redis_url)
    try:
        yield
    finally:
        await redis_client.aclose()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="会话 ID，用于区分不同用户的多轮对话")
    message: str = Field(..., min_length=1, description="本轮用户输入")
    system_prompt: str | None = Field(
        default=None,
        description="可选系统提示词，仅在新建会话第一轮生效",
    )


@app.get("/")
def read_root():
    return RedirectResponse(url="/ui")


@app.get("/ui")
def serve_ui():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.post("/chat")
async def chat_stream(req: ChatRequest):
    history = await history_store.get_messages(req.session_id)
    messages = list(history)
    if not messages:
        messages.append(
            {
                "role": "system",
                "content": req.system_prompt or DEFAULT_SYSTEM_PROMPT,
            }
        )
    messages.append({"role": "user", "content": req.message})

    async def event_generator():
        started_at = time.perf_counter()
        reply_parts: list[str] = []
        input_tokens = 0
        cache_hit_tokens = 0
        cache_miss_tokens = 0
        output_tokens = 0

        async for event in stream_chat(messages):
            if event.content:
                reply_parts.append(event.content)
                yield f"data: {json.dumps({'content': event.content}, ensure_ascii=False)}\n\n"
            if event.input_tokens is not None and event.output_tokens is not None:
                input_tokens = event.input_tokens
                cache_hit_tokens = event.cache_hit_tokens or 0
                cache_miss_tokens = event.cache_miss_tokens or 0
                output_tokens = event.output_tokens

        # 仅在流完整正常结束后才写回 Redis，避免中途断连写入半截脏历史
        full_reply = "".join(reply_parts)
        if full_reply:
            messages.append({"role": "assistant", "content": full_reply})
            await history_store.save_messages(req.session_id, messages)

        elapsed_ms = (time.perf_counter() - started_at) * 1000
        cost = calculate_cost(
            settings.llm_model,
            input_tokens,
            output_tokens,
            cache_hit_tokens=cache_hit_tokens,
        )
        turns = sum(1 for m in messages if m["role"] == "user")
        logger.info(
            "session=%s turn=%d model=%s input=%d (hit=%d, miss=%d) output=%d cost=¥%.6f elapsed=%.0fms",
            req.session_id,
            turns,
            settings.llm_model,
            input_tokens,
            cache_hit_tokens,
            cache_miss_tokens,
            output_tokens,
            cost,
            elapsed_ms,
        )

        usage_payload = {
            "session_id": req.session_id,
            "turn": turns,
            "input_tokens": input_tokens,
            "cache_hit_tokens": cache_hit_tokens,
            "cache_miss_tokens": cache_miss_tokens,
            "output_tokens": output_tokens,
            "cost": round(cost, 6),
            "elapsed_ms": round(elapsed_ms),
        }
        yield f"event: usage\ndata: {json.dumps(usage_payload, ensure_ascii=False)}\n\n"
        yield "event: done\ndata: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/chat/{session_id}/history")
async def get_chat_history(session_id: str):
    messages = await history_store.get_messages(session_id)
    return {"session_id": session_id, "count": len(messages), "messages": messages}


@app.delete("/chat/{session_id}")
async def clear_chat_history(session_id: str):
    await history_store.clear(session_id)
    return {"session_id": session_id, "cleared": True}


@app.get("/story/stream")
async def stream_story():
    async def event_generator():
        messages = [{"role": "user", "content": "讲个简短的故事"}]
        input_tokens = 0
        cache_hit_tokens = 0
        cache_miss_tokens = 0
        output_tokens = 0

        async for event in stream_chat(messages):
            if event.content:
                yield f"data: {json.dumps({'content': event.content}, ensure_ascii=False)}\n\n"
            if event.input_tokens is not None and event.output_tokens is not None:
                input_tokens = event.input_tokens
                cache_hit_tokens = event.cache_hit_tokens or 0
                cache_miss_tokens = event.cache_miss_tokens or 0
                output_tokens = event.output_tokens

        cost = calculate_cost(
            settings.llm_model,
            input_tokens,
            output_tokens,
            cache_hit_tokens=cache_hit_tokens,
        )
        logger.info(
            "model=%s input_tokens=%d (cache_hit=%d, cache_miss=%d) output_tokens=%d cost=¥%.6f",
            settings.llm_model,
            input_tokens,
            cache_hit_tokens,
            cache_miss_tokens,
            output_tokens,
            cost,
        )
        usage_payload = {
            "input_tokens": input_tokens,
            "cache_hit_tokens": cache_hit_tokens,
            "cache_miss_tokens": cache_miss_tokens,
            "output_tokens": output_tokens,
            "cost": round(cost, 6),
        }
        yield f"event: usage\ndata: {json.dumps(usage_payload, ensure_ascii=False)}\n\n"
        yield "event: done\ndata: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
