
import asyncio
import pytest

from app.rate_limiter.token_bucket import consume_token
from app.rate_limiter.redis_client import redis_client


@pytest.mark.asyncio
async def test_100_simultaneous_requests():
    user_id = 999999
    key = f"rate_limit:user:{user_id}"

    # Reset the bucket before testing
    redis_client.delete(key)

    # Run 100 Redis requests concurrently using separate threads
    results = await asyncio.gather(
        *[
            asyncio.to_thread(
                consume_token,
                user_id,
                20,
                0
            )
            for _ in range(100)
        ]
    )

    successful = sum(result["allowed"] for result in results)
    rejected = 100 - successful

    print(f"\nSuccessful requests: {successful}")
    print(f"Rejected requests: {rejected}")

    assert successful == 20
    assert rejected == 80
