import json

from redis.asyncio import Redis

from config import settings

HISTORY_KEY_PREFIX = "chat:history:"
HISTORY_TTL_SECONDS = 60 * 60 * 24  # 会话默认保留 24 小时


def create_redis_client() -> Redis:
    return Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        protocol=2,  # 兼容本机 Windows 版 Redis（RESP2）
    )


class ChatHistoryStore:
    """基于 Redis 的多轮对话历史存储（按 session_id 隔离）。"""

    def __init__(self, client: Redis, ttl_seconds: int = HISTORY_TTL_SECONDS) -> None:
        self._client = client
        self._ttl_seconds = ttl_seconds

    def _key(self, session_id: str) -> str:
        return f"{HISTORY_KEY_PREFIX}{session_id}"

    async def get_messages(self, session_id: str) -> list[dict[str, str]]:
        raw = await self._client.get(self._key(session_id))
        if not raw:
            return []
        return json.loads(raw)

    async def save_messages(
        self,
        session_id: str,
        messages: list[dict[str, str]],
    ) -> None:
        payload = json.dumps(messages, ensure_ascii=False)
        await self._client.set(
            self._key(session_id),
            payload,
            ex=self._ttl_seconds,
        )

    async def clear(self, session_id: str) -> None:
        await self._client.delete(self._key(session_id))
