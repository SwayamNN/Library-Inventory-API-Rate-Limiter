import asyncio
import os
import jwt
import httpx
import pytest

from app.rate_limiter.redis_client import redis_client

API_1 = "http://api1:8000"
API_2 = "http://api2:8000"


@pytest.mark.asyncio
async def test_rate_limit_shared_between_instances():

    email = os.environ["TEST_EMAIL"]
    password = os.environ["TEST_PASSWORD"]

    # Login and obtain JWT
    async with httpx.AsyncClient() as client:
        login_response = await client.post(
            f"{API_1}/auth/login",
            json={"email": email, "password": password}
        )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get user ID from JWT
    payload = jwt.decode(
        token,
        options={"verify_signature": False}
    )
    user_id = int(payload["sub"])

    # Reset the shared Redis bucket
    redis_key = f"rate_limit:user:{user_id}"
    redis_client.delete(redis_key)

    # Send 100 simultaneous requests across both API instances
    async def send_request(index):
        base_url = API_1 if index % 2 == 0 else API_2

        async with httpx.AsyncClient(
            base_url=base_url,
            headers=headers
        ) as client:
            return await client.get("/books/")

    responses = await asyncio.gather(
        *[send_request(i) for i in range(100)]
    )

    successful = sum(r.status_code == 200 for r in responses)
    rejected_responses = [
        r for r in responses if r.status_code == 429
    ]
    rejected = len(rejected_responses)

    print(f"\nSuccessful requests: {successful}")
    print(f"Rate-limited requests: {rejected}")

    assert successful == 20
    assert rejected == 80

    for response in rejected_responses:
        assert "Retry-After" in response.headers
        assert int(response.headers["Retry-After"]) >= 1

    redis_client.delete(redis_key)