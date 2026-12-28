
from fastapi import Depends, HTTPException, status

from app.core.dependencies import get_current_user
from app.models.user import User
from app.rate_limiter.token_bucket import consume_token


def rate_limit(
    current_user: User = Depends(get_current_user)
):
    try:
        result = consume_token(current_user.id)

    except Exception:
        # Fail closed if Redis is unavailable.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Rate limiter temporarily unavailable"
        )

    if not result["allowed"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={
                "Retry-After": str(
                    max(1, result["retry_after"])
                )
            }
        )

    return result
