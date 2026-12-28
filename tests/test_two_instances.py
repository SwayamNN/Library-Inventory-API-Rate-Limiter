
import asyncio
import os
import jwt
import httpx
import pytest

from app.rate_limiter.redis_client import redis_client


API_1 = "http://127.0.0.1:8000"
API_2 = "http://127.0.0.1:8001"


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

    # Reset the user's Redis bucket
    redis_client.delete(f"rate_limit:user:{user_id}")

    # Send requests across both API instances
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

    successful = sum(
        response.status_code == 200 for response in responses
    )

    rejected_responses = [
        response for response in responses
        if response.status_code == 429
    ]

    rejected = len(rejected_responses)

    print(f"\nSuccessful requests: {successful}")
    print(f"Rate-limited requests: {rejected}")

    # Verify request limit
    assert successful == 20
    assert rejected == 80

    # Verify HTTP 429 and Retry-After
    for response in rejected_responses:
        assert "Retry-After" in response.headers
        assert int(response.headers["Retry-After"]) >= 1

    print("HTTP 429 and Retry-After verified.")
