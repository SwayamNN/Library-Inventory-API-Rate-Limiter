
from app.rate_limiter.redis_client import redis_client


TOKEN_BUCKET_SCRIPT = """
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])

local time = redis.call("TIME")
local now = tonumber(time[1]) + tonumber(time[2]) / 1000000

local bucket = redis.call("HMGET", key, "tokens", "last_refill")
local tokens = tonumber(bucket[1])
local last_refill = tonumber(bucket[2])

if tokens == nil then
    tokens = capacity
    last_refill = now
end

local elapsed = math.max(0, now - last_refill)

if refill_rate > 0 then
    tokens = math.min(capacity, tokens + elapsed * refill_rate)
end

local allowed = 0
local retry_after = 0

if tokens >= 1 then
    tokens = tokens - 1
    allowed = 1
else
    if refill_rate > 0 then
        retry_after = math.ceil((1 - tokens) / refill_rate)
    end
end

redis.call("HSET", key, "tokens", tokens, "last_refill", now)

local ttl = 3600

if refill_rate > 0 then
    ttl = math.ceil(capacity / refill_rate) + 60
end

redis.call("EXPIRE", key, ttl)

return {allowed, retry_after, tokens}
"""


def consume_token(
    user_id: int,
    capacity: int = 20,
    refill_rate: float = 1 / 3
):
    key = f"rate_limit:user:{user_id}"

    result = redis_client.eval(
        TOKEN_BUCKET_SCRIPT,
        1,
        key,
        capacity,
        refill_rate
    )

    return {
        "allowed": bool(int(result[0])),
        "retry_after": int(result[1]),
        "remaining_tokens": float(result[2])
    }
