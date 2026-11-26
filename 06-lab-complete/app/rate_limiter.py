from hashlib import sha256
from uuid import uuid4

from fastapi import HTTPException

from app.config import settings
from app.redis_client import r


SLIDING_WINDOW = """
local time = redis.call('TIME')
local now_ms = tonumber(time[1]) * 1000 + math.floor(tonumber(time[2]) / 1000)
local window_ms = 60000
redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', now_ms - window_ms)

if redis.call('ZCARD', KEYS[1]) >= tonumber(ARGV[1]) then
    local oldest = redis.call('ZRANGE', KEYS[1], 0, 0, 'WITHSCORES')
    return math.ceil((tonumber(oldest[2]) + window_ms - now_ms) / 1000)
end

redis.call('ZADD', KEYS[1], now_ms, ARGV[2])
redis.call('PEXPIRE', KEYS[1], window_ms)
return 0
"""


def check_rate_limit(key: str) -> None:
    key_digest = sha256(key.encode("utf-8")).hexdigest()
    retry_after = r.eval(
        SLIDING_WINDOW, 1, f"agent:rate:{key_digest}",
        settings.rate_limit_per_minute, uuid4().hex,
    )
    if retry_after:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)},
        )
