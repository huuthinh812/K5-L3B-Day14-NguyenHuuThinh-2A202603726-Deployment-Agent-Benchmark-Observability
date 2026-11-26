from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app.config import settings
from app.redis_client import r


# Mock pricing: $0.00015 / 1K input tokens and $0.00060 / 1K output tokens.
NANOS_PER_USD = 1_000_000_000
INPUT_TOKEN_NANOS = 150
OUTPUT_TOKEN_NANOS = 600

RESERVE_BUDGET = """
local used = tonumber(redis.call('GET', KEYS[1]) or '0')
if used + tonumber(ARGV[1]) > tonumber(ARGV[2]) then
    return 0
end
redis.call('INCRBY', KEYS[1], ARGV[1])
redis.call('EXPIREAT', KEYS[1], ARGV[3])
return 1
"""

RECONCILE_BUDGET = """
if redis.call('EXISTS', KEYS[1]) == 1 then
    redis.call('INCRBY', KEYS[1], ARGV[1])
end
"""


@dataclass(frozen=True)
class Reservation:
    key: str
    amount_nanos: int


def _cost_nanos(input_tokens: int, output_tokens: int) -> int:
    return input_tokens * INPUT_TOKEN_NANOS + output_tokens * OUTPUT_TOKEN_NANOS


def check_budget(input_tokens: int, max_output_tokens: int) -> Reservation:
    """Reserve the maximum mock charge atomically before running the request."""
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    expires_at = int((today + timedelta(days=1)).timestamp())
    key = f"agent:budget:{today.date().isoformat()}"
    estimated = _cost_nanos(input_tokens, max_output_tokens)
    limit = int(settings.daily_budget_usd * NANOS_PER_USD)
    if not r.eval(RESERVE_BUDGET, 1, key, estimated, limit, expires_at):
        raise HTTPException(status_code=402, detail="Daily budget exceeded")
    return Reservation(key, estimated)


def record_cost(reservation: Reservation, input_tokens: int, output_tokens: int) -> None:
    actual = _cost_nanos(input_tokens, output_tokens)
    r.eval(RECONCILE_BUDGET, 1, reservation.key, actual - reservation.amount_nanos)
