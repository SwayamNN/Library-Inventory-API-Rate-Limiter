
import asyncio
import pytest

from app.rate_limiter.redis_client import redis_client
from app.rate_limiter.token_bucket import _consume_bucket


@pytest.mark.asyncio
async def test_100_simultaneous_requests():
    user_id = 999999
    key = f"rate_limit:user:{user_id}"

    redis_client.delete(key)

    results = await asyncio.gather(
        *[
            asyncio.to_thread(
                _consume_bucket,
                key,
                20,
                0
            )
            for _ in range(100)
        ]
    )

    allowed = sum(1 for result in results if result["allowed"])
    rejected = sum(1 for result in results if not result["allowed"])

    assert allowed == 20
    assert rejected == 80

    redis_client.delete(key)
